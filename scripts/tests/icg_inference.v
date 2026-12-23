module icg_inference (
    input wire CLK,
    input wire EN,
    input wire [3:0] D,
    output reg [3:0] Q
);
    always @(posedge CLK)
        if (EN) Q <= D;
endmodule
