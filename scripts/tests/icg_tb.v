`timescale 1ns/1ps

module icg_tb;
    reg CLK, EN, TE;
    wire [5:0] gated, test_gated;
    wire [2:0] buffered;
    wire [2:0] inverted;
    integer before_enable, after_enable;

    ICG_X1 g1 (.CLK(CLK), .EN(EN), .GCLK(gated[0]));
    ICG_X2 g2 (.CLK(CLK), .EN(EN), .GCLK(gated[1]));
    ICG_X4 g4 (.CLK(CLK), .EN(EN), .GCLK(gated[2]));
    ICG_X8 g8 (.CLK(CLK), .EN(EN), .GCLK(gated[3]));
    ICG_X12 g12 (.CLK(CLK), .EN(EN), .GCLK(gated[4]));
    ICG_X6 g6 (.CLK(CLK), .EN(EN), .GCLK(gated[5]));
    ICGT_X1 t1 (.CLK(CLK), .EN(EN), .TE(TE), .GCLK(test_gated[0]));
    ICGT_X2 t2 (.CLK(CLK), .EN(EN), .TE(TE), .GCLK(test_gated[1]));
    ICGT_X4 t4 (.CLK(CLK), .EN(EN), .TE(TE), .GCLK(test_gated[2]));
    ICGT_X8 t8 (.CLK(CLK), .EN(EN), .TE(TE), .GCLK(test_gated[3]));
    ICGT_X12 t12 (.CLK(CLK), .EN(EN), .TE(TE), .GCLK(test_gated[4]));
    ICGT_X6 t6 (.CLK(CLK), .EN(EN), .TE(TE), .GCLK(test_gated[5]));
    CLKBUF_X12 b12 (.A(CLK), .Y(buffered[0]));
    CLKBUF_X20 b20 (.A(CLK), .Y(buffered[1]));
    CLKBUF_X24 b24 (.A(CLK), .Y(buffered[2]));
    CLKINV_X12 i12 (.A(CLK), .Y(inverted[0]));
    CLKINV_X20 i20 (.A(CLK), .Y(inverted[1]));
    CLKINV_X24 i24 (.A(CLK), .Y(inverted[2]));

    task check;
        input expected, test_expected;
        begin
            #1;
            if (buffered !== {3{CLK}})
                $fatal(1, "Clock buffer mismatch at %t: %b", $time, buffered);
            if (inverted !== {3{~CLK}})
                $fatal(1, "Clock inverter mismatch at %t: %b", $time, inverted);
            if (gated !== {6{expected}} ||
                test_gated !== {6{test_expected}})
                $fatal(1, "ICG mismatch at %t: gated=%b test=%b expected=%b/%b",
                       $time, gated, test_gated, expected, test_expected);
        end
    endtask

    initial begin
        // Exercise every old/new EN/TE combination during a high phase.
        for (before_enable = 0; before_enable < 4; before_enable = before_enable + 1)
            for (after_enable = 0; after_enable < 4; after_enable = after_enable + 1) begin
                CLK = 0;
                EN = before_enable[0];
                TE = before_enable[1];
                check(0, 0);
                CLK = 1;
                check(before_enable[0], |before_enable[1:0]);
                EN = after_enable[0];
                check(before_enable[0], |before_enable[1:0]);
                TE = after_enable[1];
                check(before_enable[0], |before_enable[1:0]);
                CLK = 0;
                check(0, 0);
                CLK = 1;
                check(after_enable[0], |after_enable[1:0]);

                // Changes while low must be captured before the next rise.
                CLK = 0;
                check(0, 0);
                EN = before_enable[0];
                TE = before_enable[1];
                check(0, 0);
                EN = after_enable[0];
                TE = after_enable[1];
                check(0, 0);
                CLK = 1;
                check(after_enable[0], |after_enable[1:0]);
            end
        $display("EDU14 CLOCK SIMULATION PASS (twelve ICGs, three buffers, three inverters)");
        $finish;
    end
endmodule
