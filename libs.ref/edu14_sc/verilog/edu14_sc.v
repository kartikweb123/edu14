module INV_X1 (
    input wire A,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~A;
endmodule

module INV_X2 (
    input wire A,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~A;
endmodule

module INV_X4 (
    input wire A,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~A;
endmodule

module INV_X8 (
    input wire A,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~A;
endmodule

module INV_X12 (
    input wire A,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~A;
endmodule

module INV_X16 (
    input wire A,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~A;
endmodule

module INV_X20 (
    input wire A,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~A;
endmodule

module BUF_X1 (
    input wire A,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A;
endmodule

module BUF_X2 (
    input wire A,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A;
endmodule

module BUF_X4 (
    input wire A,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A;
endmodule

module BUF_X8 (
    input wire A,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A;
endmodule

module BUF_X12 (
    input wire A,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A;
endmodule

module BUF_X16 (
    input wire A,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A;
endmodule

module BUF_X20 (
    input wire A,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A;
endmodule

module CLKBUF_X12 (
    input wire A,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A;
endmodule

module CLKBUF_X20 (
    input wire A,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A;
endmodule

module CLKBUF_X24 (
    input wire A,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A;
endmodule

module NAND2_X1 (
    input wire A,
    input wire B,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~(A & B);
endmodule

module NAND2_X2 (
    input wire A,
    input wire B,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~(A & B);
endmodule

module NAND2_X4 (
    input wire A,
    input wire B,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~(A & B);
endmodule

module NAND2_X8 (
    input wire A,
    input wire B,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~(A & B);
endmodule

module NAND3_X1 (
    input wire A,
    input wire B,
    input wire C,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~(A & B & C);
endmodule

module NAND3_X2 (
    input wire A,
    input wire B,
    input wire C,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~(A & B & C);
endmodule

module NAND3_X4 (
    input wire A,
    input wire B,
    input wire C,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~(A & B & C);
endmodule

module NAND3_X8 (
    input wire A,
    input wire B,
    input wire C,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~(A & B & C);
endmodule

module NAND4_X1 (
    input wire A,
    input wire B,
    input wire C,
    input wire D,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~(A & B & C & D);
endmodule

module NAND4_X2 (
    input wire A,
    input wire B,
    input wire C,
    input wire D,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~(A & B & C & D);
endmodule

module NAND4_X4 (
    input wire A,
    input wire B,
    input wire C,
    input wire D,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~(A & B & C & D);
endmodule

module NAND4_X8 (
    input wire A,
    input wire B,
    input wire C,
    input wire D,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~(A & B & C & D);
endmodule

module NOR2_X1 (
    input wire A,
    input wire B,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~(A | B);
endmodule

module NOR2_X2 (
    input wire A,
    input wire B,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~(A | B);
endmodule

module NOR2_X4 (
    input wire A,
    input wire B,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~(A | B);
endmodule

module NOR2_X8 (
    input wire A,
    input wire B,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~(A | B);
endmodule

module NOR3_X1 (
    input wire A,
    input wire B,
    input wire C,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~(A | B | C);
endmodule

module NOR3_X2 (
    input wire A,
    input wire B,
    input wire C,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~(A | B | C);
endmodule

module NOR3_X4 (
    input wire A,
    input wire B,
    input wire C,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~(A | B | C);
endmodule

module NOR3_X8 (
    input wire A,
    input wire B,
    input wire C,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~(A | B | C);
endmodule

module NOR4_X1 (
    input wire A,
    input wire B,
    input wire C,
    input wire D,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~(A | B | C | D);
endmodule

module NOR4_X2 (
    input wire A,
    input wire B,
    input wire C,
    input wire D,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~(A | B | C | D);
endmodule

module NOR4_X4 (
    input wire A,
    input wire B,
    input wire C,
    input wire D,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~(A | B | C | D);
endmodule

module NOR4_X8 (
    input wire A,
    input wire B,
    input wire C,
    input wire D,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~(A | B | C | D);
endmodule

module AND2_X1 (
    input wire A,
    input wire B,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A & B;
endmodule

module AND2_X2 (
    input wire A,
    input wire B,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A & B;
endmodule

module AND2_X4 (
    input wire A,
    input wire B,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A & B;
endmodule

module AND2_X8 (
    input wire A,
    input wire B,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A & B;
endmodule

module AND3_X1 (
    input wire A,
    input wire B,
    input wire C,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A & B & C;
endmodule

module AND3_X2 (
    input wire A,
    input wire B,
    input wire C,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A & B & C;
endmodule

module AND3_X4 (
    input wire A,
    input wire B,
    input wire C,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A & B & C;
endmodule

module AND3_X8 (
    input wire A,
    input wire B,
    input wire C,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A & B & C;
endmodule

module AND4_X1 (
    input wire A,
    input wire B,
    input wire C,
    input wire D,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A & B & C & D;
endmodule

module AND4_X2 (
    input wire A,
    input wire B,
    input wire C,
    input wire D,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A & B & C & D;
endmodule

module AND4_X4 (
    input wire A,
    input wire B,
    input wire C,
    input wire D,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A & B & C & D;
endmodule

module AND4_X8 (
    input wire A,
    input wire B,
    input wire C,
    input wire D,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A & B & C & D;
endmodule

module OR2_X1 (
    input wire A,
    input wire B,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A | B;
endmodule

module OR2_X2 (
    input wire A,
    input wire B,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A | B;
endmodule

module OR2_X4 (
    input wire A,
    input wire B,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A | B;
endmodule

module OR2_X8 (
    input wire A,
    input wire B,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A | B;
endmodule

module OR3_X1 (
    input wire A,
    input wire B,
    input wire C,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A | B | C;
endmodule

module OR3_X2 (
    input wire A,
    input wire B,
    input wire C,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A | B | C;
endmodule

module OR3_X4 (
    input wire A,
    input wire B,
    input wire C,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A | B | C;
endmodule

module OR3_X8 (
    input wire A,
    input wire B,
    input wire C,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A | B | C;
endmodule

module OR4_X1 (
    input wire A,
    input wire B,
    input wire C,
    input wire D,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A | B | C | D;
endmodule

module OR4_X2 (
    input wire A,
    input wire B,
    input wire C,
    input wire D,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A | B | C | D;
endmodule

module OR4_X4 (
    input wire A,
    input wire B,
    input wire C,
    input wire D,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A | B | C | D;
endmodule

module OR4_X8 (
    input wire A,
    input wire B,
    input wire C,
    input wire D,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A | B | C | D;
endmodule

module XOR2_X1 (
    input wire A,
    input wire B,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A ^ B;
endmodule

module XOR2_X2 (
    input wire A,
    input wire B,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A ^ B;
endmodule

module XOR2_X4 (
    input wire A,
    input wire B,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A ^ B;
endmodule

module XOR2_X8 (
    input wire A,
    input wire B,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A ^ B;
endmodule

module XOR3_X1 (
    input wire A,
    input wire B,
    input wire C,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A ^ B ^ C;
endmodule

module XOR3_X2 (
    input wire A,
    input wire B,
    input wire C,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A ^ B ^ C;
endmodule

module XOR3_X4 (
    input wire A,
    input wire B,
    input wire C,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A ^ B ^ C;
endmodule

module XOR3_X8 (
    input wire A,
    input wire B,
    input wire C,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A ^ B ^ C;
endmodule

module XOR4_X1 (
    input wire A,
    input wire B,
    input wire C,
    input wire D,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A ^ B ^ C ^ D;
endmodule

module XOR4_X2 (
    input wire A,
    input wire B,
    input wire C,
    input wire D,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A ^ B ^ C ^ D;
endmodule

module XOR4_X4 (
    input wire A,
    input wire B,
    input wire C,
    input wire D,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A ^ B ^ C ^ D;
endmodule

module XOR4_X8 (
    input wire A,
    input wire B,
    input wire C,
    input wire D,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = A ^ B ^ C ^ D;
endmodule

module XNOR2_X1 (
    input wire A,
    input wire B,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~(A ^ B);
endmodule

module XNOR2_X2 (
    input wire A,
    input wire B,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~(A ^ B);
endmodule

module XNOR2_X4 (
    input wire A,
    input wire B,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~(A ^ B);
endmodule

module XNOR2_X8 (
    input wire A,
    input wire B,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~(A ^ B);
endmodule

module XNOR3_X1 (
    input wire A,
    input wire B,
    input wire C,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~(A ^ B ^ C);
endmodule

module XNOR3_X2 (
    input wire A,
    input wire B,
    input wire C,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~(A ^ B ^ C);
endmodule

module XNOR3_X4 (
    input wire A,
    input wire B,
    input wire C,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~(A ^ B ^ C);
endmodule

module XNOR3_X8 (
    input wire A,
    input wire B,
    input wire C,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~(A ^ B ^ C);
endmodule

module XNOR4_X1 (
    input wire A,
    input wire B,
    input wire C,
    input wire D,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~(A ^ B ^ C ^ D);
endmodule

module XNOR4_X2 (
    input wire A,
    input wire B,
    input wire C,
    input wire D,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~(A ^ B ^ C ^ D);
endmodule

module XNOR4_X4 (
    input wire A,
    input wire B,
    input wire C,
    input wire D,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~(A ^ B ^ C ^ D);
endmodule

module XNOR4_X8 (
    input wire A,
    input wire B,
    input wire C,
    input wire D,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ~(A ^ B ^ C ^ D);
endmodule

module MUX2_X1 (
    input wire A0,
    input wire A1,
    input wire S0,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ((~S0 & (A0)) | (S0 & (A1)));
endmodule

module MUX2_X2 (
    input wire A0,
    input wire A1,
    input wire S0,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ((~S0 & (A0)) | (S0 & (A1)));
endmodule

module MUX2_X4 (
    input wire A0,
    input wire A1,
    input wire S0,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ((~S0 & (A0)) | (S0 & (A1)));
endmodule

module MUX2_X8 (
    input wire A0,
    input wire A1,
    input wire S0,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ((~S0 & (A0)) | (S0 & (A1)));
endmodule

module MUX4_X1 (
    input wire A0,
    input wire A1,
    input wire A2,
    input wire A3,
    input wire S0,
    input wire S1,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ((~S1 & (((~S0 & (A0)) | (S0 & (A1))))) | (S1 & (((~S0 & (A2)) | (S0 & (A3))))));
endmodule

module MUX4_X2 (
    input wire A0,
    input wire A1,
    input wire A2,
    input wire A3,
    input wire S0,
    input wire S1,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ((~S1 & (((~S0 & (A0)) | (S0 & (A1))))) | (S1 & (((~S0 & (A2)) | (S0 & (A3))))));
endmodule

module MUX4_X4 (
    input wire A0,
    input wire A1,
    input wire A2,
    input wire A3,
    input wire S0,
    input wire S1,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ((~S1 & (((~S0 & (A0)) | (S0 & (A1))))) | (S1 & (((~S0 & (A2)) | (S0 & (A3))))));
endmodule

module MUX4_X8 (
    input wire A0,
    input wire A1,
    input wire A2,
    input wire A3,
    input wire S0,
    input wire S1,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ((~S1 & (((~S0 & (A0)) | (S0 & (A1))))) | (S1 & (((~S0 & (A2)) | (S0 & (A3))))));
endmodule

module MUX8_X1 (
    input wire A0,
    input wire A1,
    input wire A2,
    input wire A3,
    input wire A4,
    input wire A5,
    input wire A6,
    input wire A7,
    input wire S0,
    input wire S1,
    input wire S2,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ((~S2 & (((~S1 & (((~S0 & (A0)) | (S0 & (A1))))) | (S1 & (((~S0 & (A2)) | (S0 & (A3)))))))) | (S2 & (((~S1 & (((~S0 & (A4)) | (S0 & (A5))))) | (S1 & (((~S0 & (A6)) | (S0 & (A7)))))))));
endmodule

module MUX8_X2 (
    input wire A0,
    input wire A1,
    input wire A2,
    input wire A3,
    input wire A4,
    input wire A5,
    input wire A6,
    input wire A7,
    input wire S0,
    input wire S1,
    input wire S2,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ((~S2 & (((~S1 & (((~S0 & (A0)) | (S0 & (A1))))) | (S1 & (((~S0 & (A2)) | (S0 & (A3)))))))) | (S2 & (((~S1 & (((~S0 & (A4)) | (S0 & (A5))))) | (S1 & (((~S0 & (A6)) | (S0 & (A7)))))))));
endmodule

module MUX8_X4 (
    input wire A0,
    input wire A1,
    input wire A2,
    input wire A3,
    input wire A4,
    input wire A5,
    input wire A6,
    input wire A7,
    input wire S0,
    input wire S1,
    input wire S2,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ((~S2 & (((~S1 & (((~S0 & (A0)) | (S0 & (A1))))) | (S1 & (((~S0 & (A2)) | (S0 & (A3)))))))) | (S2 & (((~S1 & (((~S0 & (A4)) | (S0 & (A5))))) | (S1 & (((~S0 & (A6)) | (S0 & (A7)))))))));
endmodule

module MUX8_X8 (
    input wire A0,
    input wire A1,
    input wire A2,
    input wire A3,
    input wire A4,
    input wire A5,
    input wire A6,
    input wire A7,
    input wire S0,
    input wire S1,
    input wire S2,
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = ((~S2 & (((~S1 & (((~S0 & (A0)) | (S0 & (A1))))) | (S1 & (((~S0 & (A2)) | (S0 & (A3)))))))) | (S2 & (((~S1 & (((~S0 & (A4)) | (S0 & (A5))))) | (S1 & (((~S0 & (A6)) | (S0 & (A7)))))))));
endmodule

module DFF_X1 (
    input wire D,
    input wire CLK,
    output reg Q
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    always @(posedge CLK) begin
        Q <= D;
    end
endmodule

module DFF_X2 (
    input wire D,
    input wire CLK,
    output reg Q
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    always @(posedge CLK) begin
        Q <= D;
    end
endmodule

module DFF_X4 (
    input wire D,
    input wire CLK,
    output reg Q
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    always @(posedge CLK) begin
        Q <= D;
    end
endmodule

module DFF_X8 (
    input wire D,
    input wire CLK,
    output reg Q
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    always @(posedge CLK) begin
        Q <= D;
    end
endmodule

module DFF2_X1 (
    input wire D0,
    input wire D1,
    input wire CLK,
    output reg Q0,
    output reg Q1
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    always @(posedge CLK) begin
        Q0 <= D0;
        Q1 <= D1;
    end
endmodule

module DFF2_X2 (
    input wire D0,
    input wire D1,
    input wire CLK,
    output reg Q0,
    output reg Q1
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    always @(posedge CLK) begin
        Q0 <= D0;
        Q1 <= D1;
    end
endmodule

module DFF2_X4 (
    input wire D0,
    input wire D1,
    input wire CLK,
    output reg Q0,
    output reg Q1
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    always @(posedge CLK) begin
        Q0 <= D0;
        Q1 <= D1;
    end
endmodule

module DFF2_X8 (
    input wire D0,
    input wire D1,
    input wire CLK,
    output reg Q0,
    output reg Q1
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    always @(posedge CLK) begin
        Q0 <= D0;
        Q1 <= D1;
    end
endmodule

module DFF4_X1 (
    input wire D0,
    input wire D1,
    input wire D2,
    input wire D3,
    input wire CLK,
    output reg Q0,
    output reg Q1,
    output reg Q2,
    output reg Q3
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    always @(posedge CLK) begin
        Q0 <= D0;
        Q1 <= D1;
        Q2 <= D2;
        Q3 <= D3;
    end
endmodule

module DFF4_X2 (
    input wire D0,
    input wire D1,
    input wire D2,
    input wire D3,
    input wire CLK,
    output reg Q0,
    output reg Q1,
    output reg Q2,
    output reg Q3
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    always @(posedge CLK) begin
        Q0 <= D0;
        Q1 <= D1;
        Q2 <= D2;
        Q3 <= D3;
    end
endmodule

module DFF4_X4 (
    input wire D0,
    input wire D1,
    input wire D2,
    input wire D3,
    input wire CLK,
    output reg Q0,
    output reg Q1,
    output reg Q2,
    output reg Q3
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    always @(posedge CLK) begin
        Q0 <= D0;
        Q1 <= D1;
        Q2 <= D2;
        Q3 <= D3;
    end
endmodule

module DFF4_X8 (
    input wire D0,
    input wire D1,
    input wire D2,
    input wire D3,
    input wire CLK,
    output reg Q0,
    output reg Q1,
    output reg Q2,
    output reg Q3
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    always @(posedge CLK) begin
        Q0 <= D0;
        Q1 <= D1;
        Q2 <= D2;
        Q3 <= D3;
    end
endmodule

module DFF8_X1 (
    input wire D0,
    input wire D1,
    input wire D2,
    input wire D3,
    input wire D4,
    input wire D5,
    input wire D6,
    input wire D7,
    input wire CLK,
    output reg Q0,
    output reg Q1,
    output reg Q2,
    output reg Q3,
    output reg Q4,
    output reg Q5,
    output reg Q6,
    output reg Q7
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    always @(posedge CLK) begin
        Q0 <= D0;
        Q1 <= D1;
        Q2 <= D2;
        Q3 <= D3;
        Q4 <= D4;
        Q5 <= D5;
        Q6 <= D6;
        Q7 <= D7;
    end
endmodule

module DFF8_X2 (
    input wire D0,
    input wire D1,
    input wire D2,
    input wire D3,
    input wire D4,
    input wire D5,
    input wire D6,
    input wire D7,
    input wire CLK,
    output reg Q0,
    output reg Q1,
    output reg Q2,
    output reg Q3,
    output reg Q4,
    output reg Q5,
    output reg Q6,
    output reg Q7
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    always @(posedge CLK) begin
        Q0 <= D0;
        Q1 <= D1;
        Q2 <= D2;
        Q3 <= D3;
        Q4 <= D4;
        Q5 <= D5;
        Q6 <= D6;
        Q7 <= D7;
    end
endmodule

module DFF8_X4 (
    input wire D0,
    input wire D1,
    input wire D2,
    input wire D3,
    input wire D4,
    input wire D5,
    input wire D6,
    input wire D7,
    input wire CLK,
    output reg Q0,
    output reg Q1,
    output reg Q2,
    output reg Q3,
    output reg Q4,
    output reg Q5,
    output reg Q6,
    output reg Q7
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    always @(posedge CLK) begin
        Q0 <= D0;
        Q1 <= D1;
        Q2 <= D2;
        Q3 <= D3;
        Q4 <= D4;
        Q5 <= D5;
        Q6 <= D6;
        Q7 <= D7;
    end
endmodule

module DFF8_X8 (
    input wire D0,
    input wire D1,
    input wire D2,
    input wire D3,
    input wire D4,
    input wire D5,
    input wire D6,
    input wire D7,
    input wire CLK,
    output reg Q0,
    output reg Q1,
    output reg Q2,
    output reg Q3,
    output reg Q4,
    output reg Q5,
    output reg Q6,
    output reg Q7
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    always @(posedge CLK) begin
        Q0 <= D0;
        Q1 <= D1;
        Q2 <= D2;
        Q3 <= D3;
        Q4 <= D4;
        Q5 <= D5;
        Q6 <= D6;
        Q7 <= D7;
    end
endmodule

module SDFF_X1 (
    input wire D,
    input wire CLK,
    input wire SI,
    input wire SE,
    output reg Q
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    always @(posedge CLK) begin
        Q <= SE ? SI : D;
    end
endmodule

module SDFF_X2 (
    input wire D,
    input wire CLK,
    input wire SI,
    input wire SE,
    output reg Q
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    always @(posedge CLK) begin
        Q <= SE ? SI : D;
    end
endmodule

module SDFF_X4 (
    input wire D,
    input wire CLK,
    input wire SI,
    input wire SE,
    output reg Q
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    always @(posedge CLK) begin
        Q <= SE ? SI : D;
    end
endmodule

module SDFF_X8 (
    input wire D,
    input wire CLK,
    input wire SI,
    input wire SE,
    output reg Q
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    always @(posedge CLK) begin
        Q <= SE ? SI : D;
    end
endmodule

module SDFF2_X1 (
    input wire D0,
    input wire D1,
    input wire CLK,
    input wire SI,
    input wire SE,
    output reg Q0,
    output reg Q1
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    always @(posedge CLK) begin
        Q0 <= SE ? SI : D0;
        Q1 <= SE ? Q0 : D1;
    end
endmodule

module SDFF2_X2 (
    input wire D0,
    input wire D1,
    input wire CLK,
    input wire SI,
    input wire SE,
    output reg Q0,
    output reg Q1
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    always @(posedge CLK) begin
        Q0 <= SE ? SI : D0;
        Q1 <= SE ? Q0 : D1;
    end
endmodule

module SDFF2_X4 (
    input wire D0,
    input wire D1,
    input wire CLK,
    input wire SI,
    input wire SE,
    output reg Q0,
    output reg Q1
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    always @(posedge CLK) begin
        Q0 <= SE ? SI : D0;
        Q1 <= SE ? Q0 : D1;
    end
endmodule

module SDFF2_X8 (
    input wire D0,
    input wire D1,
    input wire CLK,
    input wire SI,
    input wire SE,
    output reg Q0,
    output reg Q1
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    always @(posedge CLK) begin
        Q0 <= SE ? SI : D0;
        Q1 <= SE ? Q0 : D1;
    end
endmodule

module SDFF4_X1 (
    input wire D0,
    input wire D1,
    input wire D2,
    input wire D3,
    input wire CLK,
    input wire SI,
    input wire SE,
    output reg Q0,
    output reg Q1,
    output reg Q2,
    output reg Q3
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    always @(posedge CLK) begin
        Q0 <= SE ? SI : D0;
        Q1 <= SE ? Q0 : D1;
        Q2 <= SE ? Q1 : D2;
        Q3 <= SE ? Q2 : D3;
    end
endmodule

module SDFF4_X2 (
    input wire D0,
    input wire D1,
    input wire D2,
    input wire D3,
    input wire CLK,
    input wire SI,
    input wire SE,
    output reg Q0,
    output reg Q1,
    output reg Q2,
    output reg Q3
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    always @(posedge CLK) begin
        Q0 <= SE ? SI : D0;
        Q1 <= SE ? Q0 : D1;
        Q2 <= SE ? Q1 : D2;
        Q3 <= SE ? Q2 : D3;
    end
endmodule

module SDFF4_X4 (
    input wire D0,
    input wire D1,
    input wire D2,
    input wire D3,
    input wire CLK,
    input wire SI,
    input wire SE,
    output reg Q0,
    output reg Q1,
    output reg Q2,
    output reg Q3
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    always @(posedge CLK) begin
        Q0 <= SE ? SI : D0;
        Q1 <= SE ? Q0 : D1;
        Q2 <= SE ? Q1 : D2;
        Q3 <= SE ? Q2 : D3;
    end
endmodule

module SDFF4_X8 (
    input wire D0,
    input wire D1,
    input wire D2,
    input wire D3,
    input wire CLK,
    input wire SI,
    input wire SE,
    output reg Q0,
    output reg Q1,
    output reg Q2,
    output reg Q3
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    always @(posedge CLK) begin
        Q0 <= SE ? SI : D0;
        Q1 <= SE ? Q0 : D1;
        Q2 <= SE ? Q1 : D2;
        Q3 <= SE ? Q2 : D3;
    end
endmodule

module SDFF8_X1 (
    input wire D0,
    input wire D1,
    input wire D2,
    input wire D3,
    input wire D4,
    input wire D5,
    input wire D6,
    input wire D7,
    input wire CLK,
    input wire SI,
    input wire SE,
    output reg Q0,
    output reg Q1,
    output reg Q2,
    output reg Q3,
    output reg Q4,
    output reg Q5,
    output reg Q6,
    output reg Q7
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    always @(posedge CLK) begin
        Q0 <= SE ? SI : D0;
        Q1 <= SE ? Q0 : D1;
        Q2 <= SE ? Q1 : D2;
        Q3 <= SE ? Q2 : D3;
        Q4 <= SE ? Q3 : D4;
        Q5 <= SE ? Q4 : D5;
        Q6 <= SE ? Q5 : D6;
        Q7 <= SE ? Q6 : D7;
    end
endmodule

module SDFF8_X2 (
    input wire D0,
    input wire D1,
    input wire D2,
    input wire D3,
    input wire D4,
    input wire D5,
    input wire D6,
    input wire D7,
    input wire CLK,
    input wire SI,
    input wire SE,
    output reg Q0,
    output reg Q1,
    output reg Q2,
    output reg Q3,
    output reg Q4,
    output reg Q5,
    output reg Q6,
    output reg Q7
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    always @(posedge CLK) begin
        Q0 <= SE ? SI : D0;
        Q1 <= SE ? Q0 : D1;
        Q2 <= SE ? Q1 : D2;
        Q3 <= SE ? Q2 : D3;
        Q4 <= SE ? Q3 : D4;
        Q5 <= SE ? Q4 : D5;
        Q6 <= SE ? Q5 : D6;
        Q7 <= SE ? Q6 : D7;
    end
endmodule

module SDFF8_X4 (
    input wire D0,
    input wire D1,
    input wire D2,
    input wire D3,
    input wire D4,
    input wire D5,
    input wire D6,
    input wire D7,
    input wire CLK,
    input wire SI,
    input wire SE,
    output reg Q0,
    output reg Q1,
    output reg Q2,
    output reg Q3,
    output reg Q4,
    output reg Q5,
    output reg Q6,
    output reg Q7
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    always @(posedge CLK) begin
        Q0 <= SE ? SI : D0;
        Q1 <= SE ? Q0 : D1;
        Q2 <= SE ? Q1 : D2;
        Q3 <= SE ? Q2 : D3;
        Q4 <= SE ? Q3 : D4;
        Q5 <= SE ? Q4 : D5;
        Q6 <= SE ? Q5 : D6;
        Q7 <= SE ? Q6 : D7;
    end
endmodule

module SDFF8_X8 (
    input wire D0,
    input wire D1,
    input wire D2,
    input wire D3,
    input wire D4,
    input wire D5,
    input wire D6,
    input wire D7,
    input wire CLK,
    input wire SI,
    input wire SE,
    output reg Q0,
    output reg Q1,
    output reg Q2,
    output reg Q3,
    output reg Q4,
    output reg Q5,
    output reg Q6,
    output reg Q7
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    always @(posedge CLK) begin
        Q0 <= SE ? SI : D0;
        Q1 <= SE ? Q0 : D1;
        Q2 <= SE ? Q1 : D2;
        Q3 <= SE ? Q2 : D3;
        Q4 <= SE ? Q3 : D4;
        Q5 <= SE ? Q4 : D5;
        Q6 <= SE ? Q5 : D6;
        Q7 <= SE ? Q6 : D7;
    end
endmodule

module ICG_X1 (
    input wire CLK,
    input wire EN,
    output wire GCLK
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    reg IQ;
    always @* begin
        if (!CLK) IQ <= EN;
    end
    assign GCLK = CLK & IQ;
endmodule

module ICG_X2 (
    input wire CLK,
    input wire EN,
    output wire GCLK
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    reg IQ;
    always @* begin
        if (!CLK) IQ <= EN;
    end
    assign GCLK = CLK & IQ;
endmodule

module ICG_X4 (
    input wire CLK,
    input wire EN,
    output wire GCLK
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    reg IQ;
    always @* begin
        if (!CLK) IQ <= EN;
    end
    assign GCLK = CLK & IQ;
endmodule

module ICG_X8 (
    input wire CLK,
    input wire EN,
    output wire GCLK
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    reg IQ;
    always @* begin
        if (!CLK) IQ <= EN;
    end
    assign GCLK = CLK & IQ;
endmodule

module ICG_X12 (
    input wire CLK,
    input wire EN,
    output wire GCLK
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    reg IQ;
    always @* begin
        if (!CLK) IQ <= EN;
    end
    assign GCLK = CLK & IQ;
endmodule

module ICGT_X1 (
    input wire CLK,
    input wire EN,
    input wire TE,
    output wire GCLK
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    reg IQ;
    always @* begin
        if (!CLK) IQ <= EN | TE;
    end
    assign GCLK = CLK & IQ;
endmodule

module ICGT_X2 (
    input wire CLK,
    input wire EN,
    input wire TE,
    output wire GCLK
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    reg IQ;
    always @* begin
        if (!CLK) IQ <= EN | TE;
    end
    assign GCLK = CLK & IQ;
endmodule

module ICGT_X4 (
    input wire CLK,
    input wire EN,
    input wire TE,
    output wire GCLK
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    reg IQ;
    always @* begin
        if (!CLK) IQ <= EN | TE;
    end
    assign GCLK = CLK & IQ;
endmodule

module ICGT_X8 (
    input wire CLK,
    input wire EN,
    input wire TE,
    output wire GCLK
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    reg IQ;
    always @* begin
        if (!CLK) IQ <= EN | TE;
    end
    assign GCLK = CLK & IQ;
endmodule

module ICGT_X12 (
    input wire CLK,
    input wire EN,
    input wire TE,
    output wire GCLK
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    reg IQ;
    always @* begin
        if (!CLK) IQ <= EN | TE;
    end
    assign GCLK = CLK & IQ;
endmodule

module TIEHI_X1 (
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = 1'b1;
endmodule

module TIELO_X1 (
    output wire Y
`ifdef USE_POWER_PINS
    , input wire VDD
    , input wire VSS
`endif
);
    assign Y = 1'b0;
endmodule
