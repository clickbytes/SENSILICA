// Verilated -*- C++ -*-
// DESCRIPTION: Verilator output: Design implementation internals
// See Vtop.h for the primary calling header

#include "Vtop__pch.h"
#include "Vtop___024root.h"

void Vtop___024root___ico_sequent__TOP__0(Vtop___024root* vlSelf);

void Vtop___024root___eval_ico(Vtop___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_ico\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    if ((1ULL & vlSelfRef.__VicoTriggered.word(0U))) {
        Vtop___024root___ico_sequent__TOP__0(vlSelf);
    }
}

VL_INLINE_OPT void Vtop___024root___ico_sequent__TOP__0(Vtop___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___ico_sequent__TOP__0\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    vlSelfRef.delta_engine__DOT__clk = vlSelfRef.clk;
    vlSelfRef.delta_engine__DOT__rst = vlSelfRef.rst;
    vlSelfRef.delta_engine__DOT__w_we = vlSelfRef.w_we;
    vlSelfRef.delta_engine__DOT__w_row = vlSelfRef.w_row;
    vlSelfRef.delta_engine__DOT__w_col = vlSelfRef.w_col;
    vlSelfRef.delta_engine__DOT__w_data = vlSelfRef.w_data;
    vlSelfRef.delta_engine__DOT__upd_valid = vlSelfRef.upd_valid;
    vlSelfRef.delta_engine__DOT__upd_col = vlSelfRef.upd_col;
    vlSelfRef.delta_engine__DOT__upd_delta = vlSelfRef.upd_delta;
    vlSelfRef.y[0U] = vlSelfRef.delta_engine__DOT__y[0U];
    vlSelfRef.y[1U] = vlSelfRef.delta_engine__DOT__y[1U];
    vlSelfRef.y[2U] = vlSelfRef.delta_engine__DOT__y[2U];
    vlSelfRef.y[3U] = vlSelfRef.delta_engine__DOT__y[3U];
    vlSelfRef.y[4U] = vlSelfRef.delta_engine__DOT__y[4U];
    vlSelfRef.y[5U] = vlSelfRef.delta_engine__DOT__y[5U];
    vlSelfRef.y[6U] = vlSelfRef.delta_engine__DOT__y[6U];
    vlSelfRef.y[7U] = vlSelfRef.delta_engine__DOT__y[7U];
    vlSelfRef.y[8U] = vlSelfRef.delta_engine__DOT__y[8U];
    vlSelfRef.y[9U] = vlSelfRef.delta_engine__DOT__y[9U];
    vlSelfRef.y[0xaU] = vlSelfRef.delta_engine__DOT__y[0xaU];
    vlSelfRef.y[0xbU] = vlSelfRef.delta_engine__DOT__y[0xbU];
    vlSelfRef.y[0xcU] = vlSelfRef.delta_engine__DOT__y[0xcU];
    vlSelfRef.y[0xdU] = vlSelfRef.delta_engine__DOT__y[0xdU];
    vlSelfRef.y[0xeU] = vlSelfRef.delta_engine__DOT__y[0xeU];
    vlSelfRef.y[0xfU] = vlSelfRef.delta_engine__DOT__y[0xfU];
    vlSelfRef.y[0x10U] = vlSelfRef.delta_engine__DOT__y[0x10U];
    vlSelfRef.y[0x11U] = vlSelfRef.delta_engine__DOT__y[0x11U];
    vlSelfRef.y[0x12U] = vlSelfRef.delta_engine__DOT__y[0x12U];
    vlSelfRef.y[0x13U] = vlSelfRef.delta_engine__DOT__y[0x13U];
    vlSelfRef.y[0x14U] = vlSelfRef.delta_engine__DOT__y[0x14U];
    vlSelfRef.y[0x15U] = vlSelfRef.delta_engine__DOT__y[0x15U];
    vlSelfRef.y[0x16U] = vlSelfRef.delta_engine__DOT__y[0x16U];
    vlSelfRef.y[0x17U] = vlSelfRef.delta_engine__DOT__y[0x17U];
    vlSelfRef.y[0x18U] = vlSelfRef.delta_engine__DOT__y[0x18U];
    vlSelfRef.y[0x19U] = vlSelfRef.delta_engine__DOT__y[0x19U];
    vlSelfRef.y[0x1aU] = vlSelfRef.delta_engine__DOT__y[0x1aU];
    vlSelfRef.y[0x1bU] = vlSelfRef.delta_engine__DOT__y[0x1bU];
    vlSelfRef.y[0x1cU] = vlSelfRef.delta_engine__DOT__y[0x1cU];
    vlSelfRef.y[0x1dU] = vlSelfRef.delta_engine__DOT__y[0x1dU];
    vlSelfRef.y[0x1eU] = vlSelfRef.delta_engine__DOT__y[0x1eU];
    vlSelfRef.y[0x1fU] = vlSelfRef.delta_engine__DOT__y[0x1fU];
}

void Vtop___024root___eval_triggers__ico(Vtop___024root* vlSelf);

bool Vtop___024root___eval_phase__ico(Vtop___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_phase__ico\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Init
    CData/*0:0*/ __VicoExecute;
    // Body
    Vtop___024root___eval_triggers__ico(vlSelf);
    __VicoExecute = vlSelfRef.__VicoTriggered.any();
    if (__VicoExecute) {
        Vtop___024root___eval_ico(vlSelf);
    }
    return (__VicoExecute);
}

void Vtop___024root___eval_act(Vtop___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_act\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
}

void Vtop___024root___nba_sequent__TOP__0(Vtop___024root* vlSelf);

void Vtop___024root___eval_nba(Vtop___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_nba\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    if ((1ULL & vlSelfRef.__VnbaTriggered.word(0U))) {
        Vtop___024root___nba_sequent__TOP__0(vlSelf);
    }
}

extern const VlWide<32>/*1023:0*/ Vtop__ConstPool__CONST_hd6b7ba52_0;

VL_INLINE_OPT void Vtop___024root___nba_sequent__TOP__0(Vtop___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___nba_sequent__TOP__0\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Init
    VlWide<32>/*1023:0*/ __Vdly__delta_engine__DOT__y;
    VL_ZERO_W(1024, __Vdly__delta_engine__DOT__y);
    CData/*7:0*/ __VdlyVal__delta_engine__DOT__w__v0;
    __VdlyVal__delta_engine__DOT__w__v0 = 0;
    CData/*5:0*/ __VdlyDim0__delta_engine__DOT__w__v0;
    __VdlyDim0__delta_engine__DOT__w__v0 = 0;
    CData/*4:0*/ __VdlyDim1__delta_engine__DOT__w__v0;
    __VdlyDim1__delta_engine__DOT__w__v0 = 0;
    CData/*0:0*/ __VdlySet__delta_engine__DOT__w__v0;
    __VdlySet__delta_engine__DOT__w__v0 = 0;
    // Body
    __Vdly__delta_engine__DOT__y[0U] = vlSelfRef.delta_engine__DOT__y[0U];
    __Vdly__delta_engine__DOT__y[1U] = vlSelfRef.delta_engine__DOT__y[1U];
    __Vdly__delta_engine__DOT__y[2U] = vlSelfRef.delta_engine__DOT__y[2U];
    __Vdly__delta_engine__DOT__y[3U] = vlSelfRef.delta_engine__DOT__y[3U];
    __Vdly__delta_engine__DOT__y[4U] = vlSelfRef.delta_engine__DOT__y[4U];
    __Vdly__delta_engine__DOT__y[5U] = vlSelfRef.delta_engine__DOT__y[5U];
    __Vdly__delta_engine__DOT__y[6U] = vlSelfRef.delta_engine__DOT__y[6U];
    __Vdly__delta_engine__DOT__y[7U] = vlSelfRef.delta_engine__DOT__y[7U];
    __Vdly__delta_engine__DOT__y[8U] = vlSelfRef.delta_engine__DOT__y[8U];
    __Vdly__delta_engine__DOT__y[9U] = vlSelfRef.delta_engine__DOT__y[9U];
    __Vdly__delta_engine__DOT__y[0xaU] = vlSelfRef.delta_engine__DOT__y[0xaU];
    __Vdly__delta_engine__DOT__y[0xbU] = vlSelfRef.delta_engine__DOT__y[0xbU];
    __Vdly__delta_engine__DOT__y[0xcU] = vlSelfRef.delta_engine__DOT__y[0xcU];
    __Vdly__delta_engine__DOT__y[0xdU] = vlSelfRef.delta_engine__DOT__y[0xdU];
    __Vdly__delta_engine__DOT__y[0xeU] = vlSelfRef.delta_engine__DOT__y[0xeU];
    __Vdly__delta_engine__DOT__y[0xfU] = vlSelfRef.delta_engine__DOT__y[0xfU];
    __Vdly__delta_engine__DOT__y[0x10U] = vlSelfRef.delta_engine__DOT__y[0x10U];
    __Vdly__delta_engine__DOT__y[0x11U] = vlSelfRef.delta_engine__DOT__y[0x11U];
    __Vdly__delta_engine__DOT__y[0x12U] = vlSelfRef.delta_engine__DOT__y[0x12U];
    __Vdly__delta_engine__DOT__y[0x13U] = vlSelfRef.delta_engine__DOT__y[0x13U];
    __Vdly__delta_engine__DOT__y[0x14U] = vlSelfRef.delta_engine__DOT__y[0x14U];
    __Vdly__delta_engine__DOT__y[0x15U] = vlSelfRef.delta_engine__DOT__y[0x15U];
    __Vdly__delta_engine__DOT__y[0x16U] = vlSelfRef.delta_engine__DOT__y[0x16U];
    __Vdly__delta_engine__DOT__y[0x17U] = vlSelfRef.delta_engine__DOT__y[0x17U];
    __Vdly__delta_engine__DOT__y[0x18U] = vlSelfRef.delta_engine__DOT__y[0x18U];
    __Vdly__delta_engine__DOT__y[0x19U] = vlSelfRef.delta_engine__DOT__y[0x19U];
    __Vdly__delta_engine__DOT__y[0x1aU] = vlSelfRef.delta_engine__DOT__y[0x1aU];
    __Vdly__delta_engine__DOT__y[0x1bU] = vlSelfRef.delta_engine__DOT__y[0x1bU];
    __Vdly__delta_engine__DOT__y[0x1cU] = vlSelfRef.delta_engine__DOT__y[0x1cU];
    __Vdly__delta_engine__DOT__y[0x1dU] = vlSelfRef.delta_engine__DOT__y[0x1dU];
    __Vdly__delta_engine__DOT__y[0x1eU] = vlSelfRef.delta_engine__DOT__y[0x1eU];
    __Vdly__delta_engine__DOT__y[0x1fU] = vlSelfRef.delta_engine__DOT__y[0x1fU];
    __VdlySet__delta_engine__DOT__w__v0 = 0U;
    if (vlSelfRef.rst) {
        vlSelfRef.delta_engine__DOT__unnamedblk1__DOT__k = 1U;
        vlSelfRef.delta_engine__DOT__unnamedblk1__DOT__k = 2U;
        vlSelfRef.delta_engine__DOT__unnamedblk1__DOT__k = 3U;
        vlSelfRef.delta_engine__DOT__unnamedblk1__DOT__k = 4U;
        vlSelfRef.delta_engine__DOT__unnamedblk1__DOT__k = 5U;
        vlSelfRef.delta_engine__DOT__unnamedblk1__DOT__k = 6U;
        vlSelfRef.delta_engine__DOT__unnamedblk1__DOT__k = 7U;
        vlSelfRef.delta_engine__DOT__unnamedblk1__DOT__k = 8U;
        vlSelfRef.delta_engine__DOT__unnamedblk1__DOT__k = 9U;
        vlSelfRef.delta_engine__DOT__unnamedblk1__DOT__k = 0xaU;
        vlSelfRef.delta_engine__DOT__unnamedblk1__DOT__k = 0xbU;
        vlSelfRef.delta_engine__DOT__unnamedblk1__DOT__k = 0xcU;
        vlSelfRef.delta_engine__DOT__unnamedblk1__DOT__k = 0xdU;
        vlSelfRef.delta_engine__DOT__unnamedblk1__DOT__k = 0xeU;
        vlSelfRef.delta_engine__DOT__unnamedblk1__DOT__k = 0xfU;
        vlSelfRef.delta_engine__DOT__unnamedblk1__DOT__k = 0x10U;
        vlSelfRef.delta_engine__DOT__unnamedblk1__DOT__k = 0x11U;
        vlSelfRef.delta_engine__DOT__unnamedblk1__DOT__k = 0x12U;
        vlSelfRef.delta_engine__DOT__unnamedblk1__DOT__k = 0x13U;
        vlSelfRef.delta_engine__DOT__unnamedblk1__DOT__k = 0x14U;
        vlSelfRef.delta_engine__DOT__unnamedblk1__DOT__k = 0x15U;
        vlSelfRef.delta_engine__DOT__unnamedblk1__DOT__k = 0x16U;
        vlSelfRef.delta_engine__DOT__unnamedblk1__DOT__k = 0x17U;
        vlSelfRef.delta_engine__DOT__unnamedblk1__DOT__k = 0x18U;
        vlSelfRef.delta_engine__DOT__unnamedblk1__DOT__k = 0x19U;
        vlSelfRef.delta_engine__DOT__unnamedblk1__DOT__k = 0x1aU;
        vlSelfRef.delta_engine__DOT__unnamedblk1__DOT__k = 0x1bU;
        vlSelfRef.delta_engine__DOT__unnamedblk1__DOT__k = 0x1cU;
        vlSelfRef.delta_engine__DOT__unnamedblk1__DOT__k = 0x1dU;
        vlSelfRef.delta_engine__DOT__unnamedblk1__DOT__k = 0x1eU;
        vlSelfRef.delta_engine__DOT__unnamedblk1__DOT__k = 0x1fU;
        vlSelfRef.delta_engine__DOT__unnamedblk1__DOT__k = 0x20U;
        __Vdly__delta_engine__DOT__y[0U] = Vtop__ConstPool__CONST_hd6b7ba52_0[0U];
        __Vdly__delta_engine__DOT__y[1U] = Vtop__ConstPool__CONST_hd6b7ba52_0[1U];
        __Vdly__delta_engine__DOT__y[2U] = Vtop__ConstPool__CONST_hd6b7ba52_0[2U];
        __Vdly__delta_engine__DOT__y[3U] = Vtop__ConstPool__CONST_hd6b7ba52_0[3U];
        __Vdly__delta_engine__DOT__y[4U] = Vtop__ConstPool__CONST_hd6b7ba52_0[4U];
        __Vdly__delta_engine__DOT__y[5U] = Vtop__ConstPool__CONST_hd6b7ba52_0[5U];
        __Vdly__delta_engine__DOT__y[6U] = Vtop__ConstPool__CONST_hd6b7ba52_0[6U];
        __Vdly__delta_engine__DOT__y[7U] = Vtop__ConstPool__CONST_hd6b7ba52_0[7U];
        __Vdly__delta_engine__DOT__y[8U] = Vtop__ConstPool__CONST_hd6b7ba52_0[8U];
        __Vdly__delta_engine__DOT__y[9U] = Vtop__ConstPool__CONST_hd6b7ba52_0[9U];
        __Vdly__delta_engine__DOT__y[0xaU] = Vtop__ConstPool__CONST_hd6b7ba52_0[0xaU];
        __Vdly__delta_engine__DOT__y[0xbU] = Vtop__ConstPool__CONST_hd6b7ba52_0[0xbU];
        __Vdly__delta_engine__DOT__y[0xcU] = Vtop__ConstPool__CONST_hd6b7ba52_0[0xcU];
        __Vdly__delta_engine__DOT__y[0xdU] = Vtop__ConstPool__CONST_hd6b7ba52_0[0xdU];
        __Vdly__delta_engine__DOT__y[0xeU] = Vtop__ConstPool__CONST_hd6b7ba52_0[0xeU];
        __Vdly__delta_engine__DOT__y[0xfU] = Vtop__ConstPool__CONST_hd6b7ba52_0[0xfU];
        __Vdly__delta_engine__DOT__y[0x10U] = Vtop__ConstPool__CONST_hd6b7ba52_0[0x10U];
        __Vdly__delta_engine__DOT__y[0x11U] = Vtop__ConstPool__CONST_hd6b7ba52_0[0x11U];
        __Vdly__delta_engine__DOT__y[0x12U] = Vtop__ConstPool__CONST_hd6b7ba52_0[0x12U];
        __Vdly__delta_engine__DOT__y[0x13U] = Vtop__ConstPool__CONST_hd6b7ba52_0[0x13U];
        __Vdly__delta_engine__DOT__y[0x14U] = Vtop__ConstPool__CONST_hd6b7ba52_0[0x14U];
        __Vdly__delta_engine__DOT__y[0x15U] = Vtop__ConstPool__CONST_hd6b7ba52_0[0x15U];
        __Vdly__delta_engine__DOT__y[0x16U] = Vtop__ConstPool__CONST_hd6b7ba52_0[0x16U];
        __Vdly__delta_engine__DOT__y[0x17U] = Vtop__ConstPool__CONST_hd6b7ba52_0[0x17U];
        __Vdly__delta_engine__DOT__y[0x18U] = Vtop__ConstPool__CONST_hd6b7ba52_0[0x18U];
        __Vdly__delta_engine__DOT__y[0x19U] = Vtop__ConstPool__CONST_hd6b7ba52_0[0x19U];
        __Vdly__delta_engine__DOT__y[0x1aU] = Vtop__ConstPool__CONST_hd6b7ba52_0[0x1aU];
        __Vdly__delta_engine__DOT__y[0x1bU] = Vtop__ConstPool__CONST_hd6b7ba52_0[0x1bU];
        __Vdly__delta_engine__DOT__y[0x1cU] = Vtop__ConstPool__CONST_hd6b7ba52_0[0x1cU];
        __Vdly__delta_engine__DOT__y[0x1dU] = Vtop__ConstPool__CONST_hd6b7ba52_0[0x1dU];
        __Vdly__delta_engine__DOT__y[0x1eU] = Vtop__ConstPool__CONST_hd6b7ba52_0[0x1eU];
        __Vdly__delta_engine__DOT__y[0x1fU] = Vtop__ConstPool__CONST_hd6b7ba52_0[0x1fU];
    } else if (vlSelfRef.upd_valid) {
        __Vdly__delta_engine__DOT__y[0U] = (vlSelfRef.delta_engine__DOT__y[0U] 
                                            + VL_MULS_III(32, 
                                                          VL_EXTENDS_II(32,8, 
                                                                        vlSelfRef.delta_engine__DOT__w
                                                                        [0U]
                                                                        [vlSelfRef.upd_col]), 
                                                          VL_EXTENDS_II(32,18, vlSelfRef.upd_delta)));
        __Vdly__delta_engine__DOT__y[1U] = (vlSelfRef.delta_engine__DOT__y[1U] 
                                            + VL_MULS_III(32, 
                                                          VL_EXTENDS_II(32,8, 
                                                                        vlSelfRef.delta_engine__DOT__w
                                                                        [1U]
                                                                        [vlSelfRef.upd_col]), 
                                                          VL_EXTENDS_II(32,18, vlSelfRef.upd_delta)));
        __Vdly__delta_engine__DOT__y[2U] = (vlSelfRef.delta_engine__DOT__y[2U] 
                                            + VL_MULS_III(32, 
                                                          VL_EXTENDS_II(32,8, 
                                                                        vlSelfRef.delta_engine__DOT__w
                                                                        [2U]
                                                                        [vlSelfRef.upd_col]), 
                                                          VL_EXTENDS_II(32,18, vlSelfRef.upd_delta)));
        __Vdly__delta_engine__DOT__y[3U] = (vlSelfRef.delta_engine__DOT__y[3U] 
                                            + VL_MULS_III(32, 
                                                          VL_EXTENDS_II(32,8, 
                                                                        vlSelfRef.delta_engine__DOT__w
                                                                        [3U]
                                                                        [vlSelfRef.upd_col]), 
                                                          VL_EXTENDS_II(32,18, vlSelfRef.upd_delta)));
        __Vdly__delta_engine__DOT__y[4U] = (vlSelfRef.delta_engine__DOT__y[4U] 
                                            + VL_MULS_III(32, 
                                                          VL_EXTENDS_II(32,8, 
                                                                        vlSelfRef.delta_engine__DOT__w
                                                                        [4U]
                                                                        [vlSelfRef.upd_col]), 
                                                          VL_EXTENDS_II(32,18, vlSelfRef.upd_delta)));
        __Vdly__delta_engine__DOT__y[5U] = (vlSelfRef.delta_engine__DOT__y[5U] 
                                            + VL_MULS_III(32, 
                                                          VL_EXTENDS_II(32,8, 
                                                                        vlSelfRef.delta_engine__DOT__w
                                                                        [5U]
                                                                        [vlSelfRef.upd_col]), 
                                                          VL_EXTENDS_II(32,18, vlSelfRef.upd_delta)));
        __Vdly__delta_engine__DOT__y[6U] = (vlSelfRef.delta_engine__DOT__y[6U] 
                                            + VL_MULS_III(32, 
                                                          VL_EXTENDS_II(32,8, 
                                                                        vlSelfRef.delta_engine__DOT__w
                                                                        [6U]
                                                                        [vlSelfRef.upd_col]), 
                                                          VL_EXTENDS_II(32,18, vlSelfRef.upd_delta)));
        __Vdly__delta_engine__DOT__y[7U] = (vlSelfRef.delta_engine__DOT__y[7U] 
                                            + VL_MULS_III(32, 
                                                          VL_EXTENDS_II(32,8, 
                                                                        vlSelfRef.delta_engine__DOT__w
                                                                        [7U]
                                                                        [vlSelfRef.upd_col]), 
                                                          VL_EXTENDS_II(32,18, vlSelfRef.upd_delta)));
        __Vdly__delta_engine__DOT__y[8U] = (vlSelfRef.delta_engine__DOT__y[8U] 
                                            + VL_MULS_III(32, 
                                                          VL_EXTENDS_II(32,8, 
                                                                        vlSelfRef.delta_engine__DOT__w
                                                                        [8U]
                                                                        [vlSelfRef.upd_col]), 
                                                          VL_EXTENDS_II(32,18, vlSelfRef.upd_delta)));
        __Vdly__delta_engine__DOT__y[9U] = (vlSelfRef.delta_engine__DOT__y[9U] 
                                            + VL_MULS_III(32, 
                                                          VL_EXTENDS_II(32,8, 
                                                                        vlSelfRef.delta_engine__DOT__w
                                                                        [9U]
                                                                        [vlSelfRef.upd_col]), 
                                                          VL_EXTENDS_II(32,18, vlSelfRef.upd_delta)));
        __Vdly__delta_engine__DOT__y[0xaU] = (vlSelfRef.delta_engine__DOT__y[0xaU] 
                                              + VL_MULS_III(32, 
                                                            VL_EXTENDS_II(32,8, 
                                                                          vlSelfRef.delta_engine__DOT__w
                                                                          [0xaU]
                                                                          [vlSelfRef.upd_col]), 
                                                            VL_EXTENDS_II(32,18, vlSelfRef.upd_delta)));
        __Vdly__delta_engine__DOT__y[0xbU] = (vlSelfRef.delta_engine__DOT__y[0xbU] 
                                              + VL_MULS_III(32, 
                                                            VL_EXTENDS_II(32,8, 
                                                                          vlSelfRef.delta_engine__DOT__w
                                                                          [0xbU]
                                                                          [vlSelfRef.upd_col]), 
                                                            VL_EXTENDS_II(32,18, vlSelfRef.upd_delta)));
        __Vdly__delta_engine__DOT__y[0xcU] = (vlSelfRef.delta_engine__DOT__y[0xcU] 
                                              + VL_MULS_III(32, 
                                                            VL_EXTENDS_II(32,8, 
                                                                          vlSelfRef.delta_engine__DOT__w
                                                                          [0xcU]
                                                                          [vlSelfRef.upd_col]), 
                                                            VL_EXTENDS_II(32,18, vlSelfRef.upd_delta)));
        __Vdly__delta_engine__DOT__y[0xdU] = (vlSelfRef.delta_engine__DOT__y[0xdU] 
                                              + VL_MULS_III(32, 
                                                            VL_EXTENDS_II(32,8, 
                                                                          vlSelfRef.delta_engine__DOT__w
                                                                          [0xdU]
                                                                          [vlSelfRef.upd_col]), 
                                                            VL_EXTENDS_II(32,18, vlSelfRef.upd_delta)));
        __Vdly__delta_engine__DOT__y[0xeU] = (vlSelfRef.delta_engine__DOT__y[0xeU] 
                                              + VL_MULS_III(32, 
                                                            VL_EXTENDS_II(32,8, 
                                                                          vlSelfRef.delta_engine__DOT__w
                                                                          [0xeU]
                                                                          [vlSelfRef.upd_col]), 
                                                            VL_EXTENDS_II(32,18, vlSelfRef.upd_delta)));
        __Vdly__delta_engine__DOT__y[0xfU] = (vlSelfRef.delta_engine__DOT__y[0xfU] 
                                              + VL_MULS_III(32, 
                                                            VL_EXTENDS_II(32,8, 
                                                                          vlSelfRef.delta_engine__DOT__w
                                                                          [0xfU]
                                                                          [vlSelfRef.upd_col]), 
                                                            VL_EXTENDS_II(32,18, vlSelfRef.upd_delta)));
        __Vdly__delta_engine__DOT__y[0x10U] = (vlSelfRef.delta_engine__DOT__y[0x10U] 
                                               + VL_MULS_III(32, 
                                                             VL_EXTENDS_II(32,8, 
                                                                           vlSelfRef.delta_engine__DOT__w
                                                                           [0x10U]
                                                                           [vlSelfRef.upd_col]), 
                                                             VL_EXTENDS_II(32,18, vlSelfRef.upd_delta)));
        __Vdly__delta_engine__DOT__y[0x11U] = (vlSelfRef.delta_engine__DOT__y[0x11U] 
                                               + VL_MULS_III(32, 
                                                             VL_EXTENDS_II(32,8, 
                                                                           vlSelfRef.delta_engine__DOT__w
                                                                           [0x11U]
                                                                           [vlSelfRef.upd_col]), 
                                                             VL_EXTENDS_II(32,18, vlSelfRef.upd_delta)));
        __Vdly__delta_engine__DOT__y[0x12U] = (vlSelfRef.delta_engine__DOT__y[0x12U] 
                                               + VL_MULS_III(32, 
                                                             VL_EXTENDS_II(32,8, 
                                                                           vlSelfRef.delta_engine__DOT__w
                                                                           [0x12U]
                                                                           [vlSelfRef.upd_col]), 
                                                             VL_EXTENDS_II(32,18, vlSelfRef.upd_delta)));
        __Vdly__delta_engine__DOT__y[0x13U] = (vlSelfRef.delta_engine__DOT__y[0x13U] 
                                               + VL_MULS_III(32, 
                                                             VL_EXTENDS_II(32,8, 
                                                                           vlSelfRef.delta_engine__DOT__w
                                                                           [0x13U]
                                                                           [vlSelfRef.upd_col]), 
                                                             VL_EXTENDS_II(32,18, vlSelfRef.upd_delta)));
        __Vdly__delta_engine__DOT__y[0x14U] = (vlSelfRef.delta_engine__DOT__y[0x14U] 
                                               + VL_MULS_III(32, 
                                                             VL_EXTENDS_II(32,8, 
                                                                           vlSelfRef.delta_engine__DOT__w
                                                                           [0x14U]
                                                                           [vlSelfRef.upd_col]), 
                                                             VL_EXTENDS_II(32,18, vlSelfRef.upd_delta)));
        __Vdly__delta_engine__DOT__y[0x15U] = (vlSelfRef.delta_engine__DOT__y[0x15U] 
                                               + VL_MULS_III(32, 
                                                             VL_EXTENDS_II(32,8, 
                                                                           vlSelfRef.delta_engine__DOT__w
                                                                           [0x15U]
                                                                           [vlSelfRef.upd_col]), 
                                                             VL_EXTENDS_II(32,18, vlSelfRef.upd_delta)));
        __Vdly__delta_engine__DOT__y[0x16U] = (vlSelfRef.delta_engine__DOT__y[0x16U] 
                                               + VL_MULS_III(32, 
                                                             VL_EXTENDS_II(32,8, 
                                                                           vlSelfRef.delta_engine__DOT__w
                                                                           [0x16U]
                                                                           [vlSelfRef.upd_col]), 
                                                             VL_EXTENDS_II(32,18, vlSelfRef.upd_delta)));
        __Vdly__delta_engine__DOT__y[0x17U] = (vlSelfRef.delta_engine__DOT__y[0x17U] 
                                               + VL_MULS_III(32, 
                                                             VL_EXTENDS_II(32,8, 
                                                                           vlSelfRef.delta_engine__DOT__w
                                                                           [0x17U]
                                                                           [vlSelfRef.upd_col]), 
                                                             VL_EXTENDS_II(32,18, vlSelfRef.upd_delta)));
        __Vdly__delta_engine__DOT__y[0x18U] = (vlSelfRef.delta_engine__DOT__y[0x18U] 
                                               + VL_MULS_III(32, 
                                                             VL_EXTENDS_II(32,8, 
                                                                           vlSelfRef.delta_engine__DOT__w
                                                                           [0x18U]
                                                                           [vlSelfRef.upd_col]), 
                                                             VL_EXTENDS_II(32,18, vlSelfRef.upd_delta)));
        __Vdly__delta_engine__DOT__y[0x19U] = (vlSelfRef.delta_engine__DOT__y[0x19U] 
                                               + VL_MULS_III(32, 
                                                             VL_EXTENDS_II(32,8, 
                                                                           vlSelfRef.delta_engine__DOT__w
                                                                           [0x19U]
                                                                           [vlSelfRef.upd_col]), 
                                                             VL_EXTENDS_II(32,18, vlSelfRef.upd_delta)));
        __Vdly__delta_engine__DOT__y[0x1aU] = (vlSelfRef.delta_engine__DOT__y[0x1aU] 
                                               + VL_MULS_III(32, 
                                                             VL_EXTENDS_II(32,8, 
                                                                           vlSelfRef.delta_engine__DOT__w
                                                                           [0x1aU]
                                                                           [vlSelfRef.upd_col]), 
                                                             VL_EXTENDS_II(32,18, vlSelfRef.upd_delta)));
        __Vdly__delta_engine__DOT__y[0x1bU] = (vlSelfRef.delta_engine__DOT__y[0x1bU] 
                                               + VL_MULS_III(32, 
                                                             VL_EXTENDS_II(32,8, 
                                                                           vlSelfRef.delta_engine__DOT__w
                                                                           [0x1bU]
                                                                           [vlSelfRef.upd_col]), 
                                                             VL_EXTENDS_II(32,18, vlSelfRef.upd_delta)));
        __Vdly__delta_engine__DOT__y[0x1cU] = (vlSelfRef.delta_engine__DOT__y[0x1cU] 
                                               + VL_MULS_III(32, 
                                                             VL_EXTENDS_II(32,8, 
                                                                           vlSelfRef.delta_engine__DOT__w
                                                                           [0x1cU]
                                                                           [vlSelfRef.upd_col]), 
                                                             VL_EXTENDS_II(32,18, vlSelfRef.upd_delta)));
        __Vdly__delta_engine__DOT__y[0x1dU] = (vlSelfRef.delta_engine__DOT__y[0x1dU] 
                                               + VL_MULS_III(32, 
                                                             VL_EXTENDS_II(32,8, 
                                                                           vlSelfRef.delta_engine__DOT__w
                                                                           [0x1dU]
                                                                           [vlSelfRef.upd_col]), 
                                                             VL_EXTENDS_II(32,18, vlSelfRef.upd_delta)));
        __Vdly__delta_engine__DOT__y[0x1eU] = (vlSelfRef.delta_engine__DOT__y[0x1eU] 
                                               + VL_MULS_III(32, 
                                                             VL_EXTENDS_II(32,8, 
                                                                           vlSelfRef.delta_engine__DOT__w
                                                                           [0x1eU]
                                                                           [vlSelfRef.upd_col]), 
                                                             VL_EXTENDS_II(32,18, vlSelfRef.upd_delta)));
        __Vdly__delta_engine__DOT__y[0x1fU] = (vlSelfRef.delta_engine__DOT__y[0x1fU] 
                                               + VL_MULS_III(32, 
                                                             VL_EXTENDS_II(32,8, 
                                                                           vlSelfRef.delta_engine__DOT__w
                                                                           [0x1fU]
                                                                           [vlSelfRef.upd_col]), 
                                                             VL_EXTENDS_II(32,18, vlSelfRef.upd_delta)));
    }
    if ((1U & (~ (IData)(vlSelfRef.rst)))) {
        if (vlSelfRef.upd_valid) {
            vlSelfRef.delta_engine__DOT__unnamedblk2__DOT__k = 1U;
            vlSelfRef.delta_engine__DOT__unnamedblk2__DOT__k = 2U;
            vlSelfRef.delta_engine__DOT__unnamedblk2__DOT__k = 3U;
            vlSelfRef.delta_engine__DOT__unnamedblk2__DOT__k = 4U;
            vlSelfRef.delta_engine__DOT__unnamedblk2__DOT__k = 5U;
            vlSelfRef.delta_engine__DOT__unnamedblk2__DOT__k = 6U;
            vlSelfRef.delta_engine__DOT__unnamedblk2__DOT__k = 7U;
            vlSelfRef.delta_engine__DOT__unnamedblk2__DOT__k = 8U;
            vlSelfRef.delta_engine__DOT__unnamedblk2__DOT__k = 9U;
            vlSelfRef.delta_engine__DOT__unnamedblk2__DOT__k = 0xaU;
            vlSelfRef.delta_engine__DOT__unnamedblk2__DOT__k = 0xbU;
            vlSelfRef.delta_engine__DOT__unnamedblk2__DOT__k = 0xcU;
            vlSelfRef.delta_engine__DOT__unnamedblk2__DOT__k = 0xdU;
            vlSelfRef.delta_engine__DOT__unnamedblk2__DOT__k = 0xeU;
            vlSelfRef.delta_engine__DOT__unnamedblk2__DOT__k = 0xfU;
            vlSelfRef.delta_engine__DOT__unnamedblk2__DOT__k = 0x10U;
            vlSelfRef.delta_engine__DOT__unnamedblk2__DOT__k = 0x11U;
            vlSelfRef.delta_engine__DOT__unnamedblk2__DOT__k = 0x12U;
            vlSelfRef.delta_engine__DOT__unnamedblk2__DOT__k = 0x13U;
            vlSelfRef.delta_engine__DOT__unnamedblk2__DOT__k = 0x14U;
            vlSelfRef.delta_engine__DOT__unnamedblk2__DOT__k = 0x15U;
            vlSelfRef.delta_engine__DOT__unnamedblk2__DOT__k = 0x16U;
            vlSelfRef.delta_engine__DOT__unnamedblk2__DOT__k = 0x17U;
            vlSelfRef.delta_engine__DOT__unnamedblk2__DOT__k = 0x18U;
            vlSelfRef.delta_engine__DOT__unnamedblk2__DOT__k = 0x19U;
            vlSelfRef.delta_engine__DOT__unnamedblk2__DOT__k = 0x1aU;
            vlSelfRef.delta_engine__DOT__unnamedblk2__DOT__k = 0x1bU;
            vlSelfRef.delta_engine__DOT__unnamedblk2__DOT__k = 0x1cU;
            vlSelfRef.delta_engine__DOT__unnamedblk2__DOT__k = 0x1dU;
            vlSelfRef.delta_engine__DOT__unnamedblk2__DOT__k = 0x1eU;
            vlSelfRef.delta_engine__DOT__unnamedblk2__DOT__k = 0x1fU;
            vlSelfRef.delta_engine__DOT__unnamedblk2__DOT__k = 0x20U;
        }
    }
    if (vlSelfRef.w_we) {
        __VdlyVal__delta_engine__DOT__w__v0 = vlSelfRef.w_data;
        __VdlyDim0__delta_engine__DOT__w__v0 = vlSelfRef.w_col;
        __VdlyDim1__delta_engine__DOT__w__v0 = vlSelfRef.w_row;
        __VdlySet__delta_engine__DOT__w__v0 = 1U;
    }
    vlSelfRef.delta_engine__DOT__y[0U] = __Vdly__delta_engine__DOT__y[0U];
    vlSelfRef.delta_engine__DOT__y[1U] = __Vdly__delta_engine__DOT__y[1U];
    vlSelfRef.delta_engine__DOT__y[2U] = __Vdly__delta_engine__DOT__y[2U];
    vlSelfRef.delta_engine__DOT__y[3U] = __Vdly__delta_engine__DOT__y[3U];
    vlSelfRef.delta_engine__DOT__y[4U] = __Vdly__delta_engine__DOT__y[4U];
    vlSelfRef.delta_engine__DOT__y[5U] = __Vdly__delta_engine__DOT__y[5U];
    vlSelfRef.delta_engine__DOT__y[6U] = __Vdly__delta_engine__DOT__y[6U];
    vlSelfRef.delta_engine__DOT__y[7U] = __Vdly__delta_engine__DOT__y[7U];
    vlSelfRef.delta_engine__DOT__y[8U] = __Vdly__delta_engine__DOT__y[8U];
    vlSelfRef.delta_engine__DOT__y[9U] = __Vdly__delta_engine__DOT__y[9U];
    vlSelfRef.delta_engine__DOT__y[0xaU] = __Vdly__delta_engine__DOT__y[0xaU];
    vlSelfRef.delta_engine__DOT__y[0xbU] = __Vdly__delta_engine__DOT__y[0xbU];
    vlSelfRef.delta_engine__DOT__y[0xcU] = __Vdly__delta_engine__DOT__y[0xcU];
    vlSelfRef.delta_engine__DOT__y[0xdU] = __Vdly__delta_engine__DOT__y[0xdU];
    vlSelfRef.delta_engine__DOT__y[0xeU] = __Vdly__delta_engine__DOT__y[0xeU];
    vlSelfRef.delta_engine__DOT__y[0xfU] = __Vdly__delta_engine__DOT__y[0xfU];
    vlSelfRef.delta_engine__DOT__y[0x10U] = __Vdly__delta_engine__DOT__y[0x10U];
    vlSelfRef.delta_engine__DOT__y[0x11U] = __Vdly__delta_engine__DOT__y[0x11U];
    vlSelfRef.delta_engine__DOT__y[0x12U] = __Vdly__delta_engine__DOT__y[0x12U];
    vlSelfRef.delta_engine__DOT__y[0x13U] = __Vdly__delta_engine__DOT__y[0x13U];
    vlSelfRef.delta_engine__DOT__y[0x14U] = __Vdly__delta_engine__DOT__y[0x14U];
    vlSelfRef.delta_engine__DOT__y[0x15U] = __Vdly__delta_engine__DOT__y[0x15U];
    vlSelfRef.delta_engine__DOT__y[0x16U] = __Vdly__delta_engine__DOT__y[0x16U];
    vlSelfRef.delta_engine__DOT__y[0x17U] = __Vdly__delta_engine__DOT__y[0x17U];
    vlSelfRef.delta_engine__DOT__y[0x18U] = __Vdly__delta_engine__DOT__y[0x18U];
    vlSelfRef.delta_engine__DOT__y[0x19U] = __Vdly__delta_engine__DOT__y[0x19U];
    vlSelfRef.delta_engine__DOT__y[0x1aU] = __Vdly__delta_engine__DOT__y[0x1aU];
    vlSelfRef.delta_engine__DOT__y[0x1bU] = __Vdly__delta_engine__DOT__y[0x1bU];
    vlSelfRef.delta_engine__DOT__y[0x1cU] = __Vdly__delta_engine__DOT__y[0x1cU];
    vlSelfRef.delta_engine__DOT__y[0x1dU] = __Vdly__delta_engine__DOT__y[0x1dU];
    vlSelfRef.delta_engine__DOT__y[0x1eU] = __Vdly__delta_engine__DOT__y[0x1eU];
    vlSelfRef.delta_engine__DOT__y[0x1fU] = __Vdly__delta_engine__DOT__y[0x1fU];
    if (__VdlySet__delta_engine__DOT__w__v0) {
        vlSelfRef.delta_engine__DOT__w[__VdlyDim1__delta_engine__DOT__w__v0][__VdlyDim0__delta_engine__DOT__w__v0] 
            = __VdlyVal__delta_engine__DOT__w__v0;
    }
    vlSelfRef.y[0U] = vlSelfRef.delta_engine__DOT__y[0U];
    vlSelfRef.y[1U] = vlSelfRef.delta_engine__DOT__y[1U];
    vlSelfRef.y[2U] = vlSelfRef.delta_engine__DOT__y[2U];
    vlSelfRef.y[3U] = vlSelfRef.delta_engine__DOT__y[3U];
    vlSelfRef.y[4U] = vlSelfRef.delta_engine__DOT__y[4U];
    vlSelfRef.y[5U] = vlSelfRef.delta_engine__DOT__y[5U];
    vlSelfRef.y[6U] = vlSelfRef.delta_engine__DOT__y[6U];
    vlSelfRef.y[7U] = vlSelfRef.delta_engine__DOT__y[7U];
    vlSelfRef.y[8U] = vlSelfRef.delta_engine__DOT__y[8U];
    vlSelfRef.y[9U] = vlSelfRef.delta_engine__DOT__y[9U];
    vlSelfRef.y[0xaU] = vlSelfRef.delta_engine__DOT__y[0xaU];
    vlSelfRef.y[0xbU] = vlSelfRef.delta_engine__DOT__y[0xbU];
    vlSelfRef.y[0xcU] = vlSelfRef.delta_engine__DOT__y[0xcU];
    vlSelfRef.y[0xdU] = vlSelfRef.delta_engine__DOT__y[0xdU];
    vlSelfRef.y[0xeU] = vlSelfRef.delta_engine__DOT__y[0xeU];
    vlSelfRef.y[0xfU] = vlSelfRef.delta_engine__DOT__y[0xfU];
    vlSelfRef.y[0x10U] = vlSelfRef.delta_engine__DOT__y[0x10U];
    vlSelfRef.y[0x11U] = vlSelfRef.delta_engine__DOT__y[0x11U];
    vlSelfRef.y[0x12U] = vlSelfRef.delta_engine__DOT__y[0x12U];
    vlSelfRef.y[0x13U] = vlSelfRef.delta_engine__DOT__y[0x13U];
    vlSelfRef.y[0x14U] = vlSelfRef.delta_engine__DOT__y[0x14U];
    vlSelfRef.y[0x15U] = vlSelfRef.delta_engine__DOT__y[0x15U];
    vlSelfRef.y[0x16U] = vlSelfRef.delta_engine__DOT__y[0x16U];
    vlSelfRef.y[0x17U] = vlSelfRef.delta_engine__DOT__y[0x17U];
    vlSelfRef.y[0x18U] = vlSelfRef.delta_engine__DOT__y[0x18U];
    vlSelfRef.y[0x19U] = vlSelfRef.delta_engine__DOT__y[0x19U];
    vlSelfRef.y[0x1aU] = vlSelfRef.delta_engine__DOT__y[0x1aU];
    vlSelfRef.y[0x1bU] = vlSelfRef.delta_engine__DOT__y[0x1bU];
    vlSelfRef.y[0x1cU] = vlSelfRef.delta_engine__DOT__y[0x1cU];
    vlSelfRef.y[0x1dU] = vlSelfRef.delta_engine__DOT__y[0x1dU];
    vlSelfRef.y[0x1eU] = vlSelfRef.delta_engine__DOT__y[0x1eU];
    vlSelfRef.y[0x1fU] = vlSelfRef.delta_engine__DOT__y[0x1fU];
}

void Vtop___024root___eval_triggers__act(Vtop___024root* vlSelf);

bool Vtop___024root___eval_phase__act(Vtop___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_phase__act\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Init
    VlTriggerVec<1> __VpreTriggered;
    CData/*0:0*/ __VactExecute;
    // Body
    Vtop___024root___eval_triggers__act(vlSelf);
    __VactExecute = vlSelfRef.__VactTriggered.any();
    if (__VactExecute) {
        __VpreTriggered.andNot(vlSelfRef.__VactTriggered, vlSelfRef.__VnbaTriggered);
        vlSelfRef.__VnbaTriggered.thisOr(vlSelfRef.__VactTriggered);
        Vtop___024root___eval_act(vlSelf);
    }
    return (__VactExecute);
}

bool Vtop___024root___eval_phase__nba(Vtop___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_phase__nba\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Init
    CData/*0:0*/ __VnbaExecute;
    // Body
    __VnbaExecute = vlSelfRef.__VnbaTriggered.any();
    if (__VnbaExecute) {
        Vtop___024root___eval_nba(vlSelf);
        vlSelfRef.__VnbaTriggered.clear();
    }
    return (__VnbaExecute);
}

#ifdef VL_DEBUG
VL_ATTR_COLD void Vtop___024root___dump_triggers__ico(Vtop___024root* vlSelf);
#endif  // VL_DEBUG
#ifdef VL_DEBUG
VL_ATTR_COLD void Vtop___024root___dump_triggers__nba(Vtop___024root* vlSelf);
#endif  // VL_DEBUG
#ifdef VL_DEBUG
VL_ATTR_COLD void Vtop___024root___dump_triggers__act(Vtop___024root* vlSelf);
#endif  // VL_DEBUG

void Vtop___024root___eval(Vtop___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Init
    IData/*31:0*/ __VicoIterCount;
    CData/*0:0*/ __VicoContinue;
    IData/*31:0*/ __VnbaIterCount;
    CData/*0:0*/ __VnbaContinue;
    // Body
    __VicoIterCount = 0U;
    vlSelfRef.__VicoFirstIteration = 1U;
    __VicoContinue = 1U;
    while (__VicoContinue) {
        if (VL_UNLIKELY((0x64U < __VicoIterCount))) {
#ifdef VL_DEBUG
            Vtop___024root___dump_triggers__ico(vlSelf);
#endif
            VL_FATAL_MT("/home/ppotepa/git/SENSILICA/hardware/rtl/delta_engine.sv", 5, "", "Input combinational region did not converge.");
        }
        __VicoIterCount = ((IData)(1U) + __VicoIterCount);
        __VicoContinue = 0U;
        if (Vtop___024root___eval_phase__ico(vlSelf)) {
            __VicoContinue = 1U;
        }
        vlSelfRef.__VicoFirstIteration = 0U;
    }
    __VnbaIterCount = 0U;
    __VnbaContinue = 1U;
    while (__VnbaContinue) {
        if (VL_UNLIKELY((0x64U < __VnbaIterCount))) {
#ifdef VL_DEBUG
            Vtop___024root___dump_triggers__nba(vlSelf);
#endif
            VL_FATAL_MT("/home/ppotepa/git/SENSILICA/hardware/rtl/delta_engine.sv", 5, "", "NBA region did not converge.");
        }
        __VnbaIterCount = ((IData)(1U) + __VnbaIterCount);
        __VnbaContinue = 0U;
        vlSelfRef.__VactIterCount = 0U;
        vlSelfRef.__VactContinue = 1U;
        while (vlSelfRef.__VactContinue) {
            if (VL_UNLIKELY((0x64U < vlSelfRef.__VactIterCount))) {
#ifdef VL_DEBUG
                Vtop___024root___dump_triggers__act(vlSelf);
#endif
                VL_FATAL_MT("/home/ppotepa/git/SENSILICA/hardware/rtl/delta_engine.sv", 5, "", "Active region did not converge.");
            }
            vlSelfRef.__VactIterCount = ((IData)(1U) 
                                         + vlSelfRef.__VactIterCount);
            vlSelfRef.__VactContinue = 0U;
            if (Vtop___024root___eval_phase__act(vlSelf)) {
                vlSelfRef.__VactContinue = 1U;
            }
        }
        if (Vtop___024root___eval_phase__nba(vlSelf)) {
            __VnbaContinue = 1U;
        }
    }
}

#ifdef VL_DEBUG
void Vtop___024root___eval_debug_assertions(Vtop___024root* vlSelf) {
    (void)vlSelf;  // Prevent unused variable warning
    Vtop__Syms* const __restrict vlSymsp VL_ATTR_UNUSED = vlSelf->vlSymsp;
    VL_DEBUG_IF(VL_DBG_MSGF("+    Vtop___024root___eval_debug_assertions\n"); );
    auto& vlSelfRef = std::ref(*vlSelf).get();
    // Body
    if (VL_UNLIKELY((vlSelfRef.clk & 0xfeU))) {
        Verilated::overWidthError("clk");}
    if (VL_UNLIKELY((vlSelfRef.rst & 0xfeU))) {
        Verilated::overWidthError("rst");}
    if (VL_UNLIKELY((vlSelfRef.w_we & 0xfeU))) {
        Verilated::overWidthError("w_we");}
    if (VL_UNLIKELY((vlSelfRef.w_row & 0xe0U))) {
        Verilated::overWidthError("w_row");}
    if (VL_UNLIKELY((vlSelfRef.w_col & 0xc0U))) {
        Verilated::overWidthError("w_col");}
    if (VL_UNLIKELY((vlSelfRef.upd_valid & 0xfeU))) {
        Verilated::overWidthError("upd_valid");}
    if (VL_UNLIKELY((vlSelfRef.upd_col & 0xc0U))) {
        Verilated::overWidthError("upd_col");}
    if (VL_UNLIKELY((vlSelfRef.upd_delta & 0xfffc0000U))) {
        Verilated::overWidthError("upd_delta");}
}
#endif  // VL_DEBUG
