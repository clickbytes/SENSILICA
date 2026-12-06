// Verilated -*- C++ -*-
// DESCRIPTION: Verilator output: Design internal header
// See Vtop.h for the primary calling header

#ifndef VERILATED_VTOP___024ROOT_H_
#define VERILATED_VTOP___024ROOT_H_  // guard

#include "verilated.h"


class Vtop__Syms;

class alignas(VL_CACHE_LINE_BYTES) Vtop___024root final : public VerilatedModule {
  public:

    // DESIGN SPECIFIC STATE
    VL_IN8(clk,0,0);
    VL_IN8(rst,0,0);
    VL_IN8(w_we,0,0);
    VL_IN8(w_row,4,0);
    VL_IN8(w_col,5,0);
    VL_IN8(w_data,7,0);
    VL_IN8(upd_valid,0,0);
    VL_IN8(upd_col,5,0);
    CData/*0:0*/ delta_engine__DOT__clk;
    CData/*0:0*/ delta_engine__DOT__rst;
    CData/*0:0*/ delta_engine__DOT__w_we;
    CData/*4:0*/ delta_engine__DOT__w_row;
    CData/*5:0*/ delta_engine__DOT__w_col;
    CData/*7:0*/ delta_engine__DOT__w_data;
    CData/*0:0*/ delta_engine__DOT__upd_valid;
    CData/*5:0*/ delta_engine__DOT__upd_col;
    CData/*0:0*/ __VstlFirstIteration;
    CData/*0:0*/ __VicoFirstIteration;
    CData/*0:0*/ __Vtrigprevexpr___TOP__clk__0;
    CData/*0:0*/ __VactContinue;
    VL_IN(upd_delta,17,0);
    VL_OUTW(y,1023,0,32);
    IData/*17:0*/ delta_engine__DOT__upd_delta;
    VlWide<32>/*1023:0*/ delta_engine__DOT__y;
    IData/*31:0*/ delta_engine__DOT__unnamedblk1__DOT__k;
    IData/*31:0*/ delta_engine__DOT__unnamedblk2__DOT__k;
    IData/*31:0*/ __VactIterCount;
    VlUnpacked<VlUnpacked<CData/*7:0*/, 64>, 32> delta_engine__DOT__w;
    VlTriggerVec<1> __VstlTriggered;
    VlTriggerVec<1> __VicoTriggered;
    VlTriggerVec<1> __VactTriggered;
    VlTriggerVec<1> __VnbaTriggered;

    // INTERNAL VARIABLES
    Vtop__Syms* const vlSymsp;

    // PARAMETERS
    static constexpr IData/*31:0*/ delta_engine__DOT__M = 0x00000020U;
    static constexpr IData/*31:0*/ delta_engine__DOT__N = 0x00000040U;

    // CONSTRUCTORS
    Vtop___024root(Vtop__Syms* symsp, const char* v__name);
    ~Vtop___024root();
    VL_UNCOPYABLE(Vtop___024root);

    // INTERNAL METHODS
    void __Vconfigure(bool first);
};


#endif  // guard
