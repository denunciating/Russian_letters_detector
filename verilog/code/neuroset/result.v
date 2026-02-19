module result(clk,enable,STOP,memstartp,read_addressp,qp,re,RESULT);

parameter SIZE_1=0;
parameter SIZE_2=0;
parameter SIZE_3=0;
parameter SIZE_4=0;
parameter SIZE_address_pix=0;

input clk,enable;
output reg STOP;
input [SIZE_address_pix-1:0] memstartp;
input [SIZE_1-1:0] qp;
output reg re;
output reg [SIZE_address_pix-1:0] read_addressp;
output reg [5:0] RESULT;

reg [5:0] marker;
reg signed [SIZE_1-1:0] buff;

wire signed [SIZE_1-1:0]  p1;
always @(posedge clk)
begin
if (enable==1)
begin
re=1;
case (marker)
	0: begin read_addressp=memstartp+0; end
	1: begin read_addressp=memstartp+1; buff = 0; end
	2: begin read_addressp=memstartp+2; if (p1>=buff) begin buff=p1; RESULT=0; end end
	3: begin read_addressp=memstartp+3; if (p1>=buff) begin buff=p1; RESULT=1; end end
	4: begin read_addressp=memstartp+4; if (p1>=buff) begin buff=p1; RESULT=2; end end
	5: begin read_addressp=memstartp+5; if (p1>=buff) begin buff=p1; RESULT=3; end end
	6: begin read_addressp=memstartp+6; if (p1>=buff) begin buff=p1; RESULT=4; end end
	7: begin read_addressp=memstartp+7; if (p1>=buff) begin buff=p1; RESULT=5; end end
	8: begin read_addressp=memstartp+8; if (p1>=buff) begin buff=p1; RESULT=6; end end
	9: begin read_addressp=memstartp+9; if (p1>=buff) begin buff=p1; RESULT=7; end end
	10: begin read_addressp=memstartp+10; if (p1>=buff) begin buff=p1; RESULT=8; end end
	11: begin read_addressp=memstartp+11; if (p1>=buff) begin buff=p1; RESULT=9; end end
	12: begin read_addressp=memstartp+12; if (p1>=buff) begin buff=p1; RESULT=10; end end
	13: begin read_addressp=memstartp+13; if (p1>=buff) begin buff=p1; RESULT=11; end end
	14: begin read_addressp=memstartp+14; if (p1>=buff) begin buff=p1; RESULT=12; end end
	15: begin read_addressp=memstartp+15; if (p1>=buff) begin buff=p1; RESULT=13; end end
	16: begin read_addressp=memstartp+16; if (p1>=buff) begin buff=p1; RESULT=14; end end
	17: begin read_addressp=memstartp+17; if (p1>=buff) begin buff=p1; RESULT=15; end end
	18: begin read_addressp=memstartp+18; if (p1>=buff) begin buff=p1; RESULT=16; end end
	19: begin read_addressp=memstartp+19; if (p1>=buff) begin buff=p1; RESULT=17; end end
	20: begin read_addressp=memstartp+20; if (p1>=buff) begin buff=p1; RESULT=18; end end
	21: begin read_addressp=memstartp+21; if (p1>=buff) begin buff=p1; RESULT=19; end end
	22: begin read_addressp=memstartp+22; if (p1>=buff) begin buff=p1; RESULT=20; end end
	23: begin read_addressp=memstartp+23; if (p1>=buff) begin buff=p1; RESULT=21; end end
	24: begin read_addressp=memstartp+24; if (p1>=buff) begin buff=p1; RESULT=22; end end
	25: begin read_addressp=memstartp+25; if (p1>=buff) begin buff=p1; RESULT=23; end end
	26: begin read_addressp=memstartp+26; if (p1>=buff) begin buff=p1; RESULT=24; end end
	27: begin read_addressp=memstartp+27; if (p1>=buff) begin buff=p1; RESULT=25; end end
	28: begin read_addressp=memstartp+28; if (p1>=buff) begin buff=p1; RESULT=26; end end
	29: begin read_addressp=memstartp+29; if (p1>=buff) begin buff=p1; RESULT=27; end end
	30: begin read_addressp=memstartp+30; if (p1>=buff) begin buff=p1; RESULT=28; end end
	31: begin read_addressp=memstartp+31; if (p1>=buff) begin buff=p1; RESULT=29; end end
	32: begin read_addressp=memstartp+32; if (p1>=buff) begin buff=p1; RESULT=30; end end
	33: begin read_addressp=memstartp+33; if (p1>=buff) begin buff=p1; RESULT=31; end end
	34: begin read_addressp=memstartp+34; if (p1>=buff) begin buff=p1; RESULT=32; end end
	35: begin read_addressp=memstartp+35; if (p1>=buff) begin buff=p1; RESULT=33; end STOP=1; end
	default: $display("Check case result");
endcase
marker=marker+1;
end
else 
begin
re=0;
marker=0;
STOP=0;
end
end

assign p1=qp[SIZE_1-1:0];
endmodule
