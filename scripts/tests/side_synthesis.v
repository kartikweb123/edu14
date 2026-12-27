module side_synthesis (
    input  wire       clk,
    input  wire       en,
    input  wire [7:0] a,
    input  wire [7:0] b,
    input  wire [7:0] c,
    input  wire [7:0] d,
    input  wire [7:0] e,
    input  wire [7:0] f,
    input  wire [2:0] sel,
    output reg  [7:0] q0,
    output reg  [7:0] q1,
    output reg  [7:0] q2,
    output reg  [7:0] q3,
    output reg  [7:0] q4,
    output reg  [7:0] q5,
    output reg  [7:0] q6,
    output reg  [7:0] q7,
    output wire [7:0] y_aoi21,
    output wire [7:0] y_oai21,
    output wire [7:0] y_aoi22,
    output wire [7:0] y_oai22,
    output wire [8:0] add0,
    output wire [8:0] add1,
    output wire [7:0] mux0,
    output wire [7:0] mux4,
    output wire [7:0] xor_chain
);
    assign y_aoi21 = ~((a & b) | c);
    assign y_oai21 = ~((a | b) & c);
    assign y_aoi22 = ~((a & b) | (c & d));
    assign y_oai22 = ~((a | b) & (c | d));

    assign add0 = {1'b0, a} + {1'b0, b} + {8'b0, c[0]};
    assign add1 = {1'b0, c} + {1'b0, d} + {8'b0, e[0]};

    assign mux0 = sel[0] ? a : b;
    assign mux4 = sel[1]
        ? (sel[0] ? a : b)
        : (sel[0] ? c : d);

    assign xor_chain = a ^ b ^ c ^ d;

    always @(posedge clk) begin
        q0 <= y_aoi21;
        q1 <= y_oai21;
        q2 <= y_aoi22;
        q3 <= y_oai22;

        if (en)
            q4 <= e;
        else
            q4 <= q4;

        if (sel[0])
            q5 <= add0[7:0] ^ add1[7:0];
        else
            q5 <= mux4;

        if (en)
            q6 <= f;
        else
            q6 <= q6;

        q7 <= mux0 ^ xor_chain;
    end
endmodule
