#!/usr/bin/env python3
"""
Mario Kart 8 Deluxe (v4.0.1) Aspect Ratio & UI Patcher
Generates both the ExeFS aspect ratio patch (4.0.1.pchtxt) and the
adjusted RomFS UI archives (cmn + all 15 language folders).
"""

import argparse
import os
import struct
import sys

try:
    import oead
except ImportError:
    sys.exit("Error: 'oead' is required. Install it via: pip install oead")

NSOBID_V401 = "158C0C7399AABD7BF83795C2EF3484C7"
TARGET_ARCHIVES = ("menu.sarc", "common.sarc", "race.sarc", "am.sarc", "bgm_player.sarc")

SKIP_KEYWORDS = (
    "bg",
    "background",
    "mn_titlescene_00",
    "cm_fade",
    "cm_page_fader",
    "cm_page_dialog",
    "cm_window_00",
    "cm_loadscreen",
    "cm_loadwin",
    "cm_underbase",
    "rc_page_racepause",
    "rc_pause_cmn_00",
    "cm_l_switchbtns_00",
    "bgm_soundtest_01",
    "am_l_panel_00",
)

CUSTOM_PANES = {
    "mn_topmenunx_00.szs": ("N_Btn_00",),
    "mn_racestart_00.szs": ("T_RaceStart_00",),
    "mn_l_charawin_00.szs": (
        "N_ColorYoshi_00",
        "N_ColorHeyho_00",
        "N_ColorMario_00",
        "N_SplatoonLogo_00",
        "N_LinkLogo_00",
        "N_ColorCatherine_00",
        "N_ColorAnimal_00",
        "N_MiiLogo_00",
        "N_MiiRacingSuit_00",
    ),
    "mn_l_charawinslctbtn_00.szs": ("N_Chara_00", "N_Mii_00"),
    "mn_ghostslct_00.szs": ("N_Btn_00", "N_Timeline_00", "N_IconArea_00", "N_Guide_00", "N_Name_00"),
    "cm_l_window_00.szs": ("N_WinBase_00",),
    "cm_window_00.szs": ("L_WinBtn_L", "L_WinBtn_R", "L_WinBtn_C"),
    "mn_page_dialog_catalog.szs": (
        "N_WinBase_00",
        "P_Catalog_00",
        "P_CourseSet_00",
        "T_Text_00",
        "L_WinBtn_L",
        "L_WinBtn_R",
        "L_WinBtn_C",
    ),
    "mn_page_dialog_shop.szs": (
        "N_WinBase_00",
        "P_Catalog_00",
        "P_CourseSet_00",
        "T_Text_00",
        "L_WinBtn_L",
        "L_WinBtn_R",
        "L_WinBtn_C",
    ),
    "cm_l_backbtn_00.szs": ("N_IconText_00",),
    "cm_l_okbtn_00.szs": ("N_IconText_00", "N_LobbyIcon_00"),
    "cm_l_cmnbtn_00.szs": ("N_All_00",),
    "cm_l_changebtn_00.szs": ("N_All_00",),
    "rc_pause_sg_00.szs": (
        "N_WindowBG_00",
        "L_SwitchBtnT_00",
        "L_SwitchBtnT_01",
        "L_SwitchBtnT_02",
        "L_SwitchBtnT_03",
    ),
    "rc_pause_sgounce_00.szs": (
        "N_WindowBG_00",
        "L_SwitchBtnT_00",
        "L_SwitchBtnT_01",
        "L_SwitchBtnT_02",
        "L_SwitchBtnT_03",
    ),
    "bgm_soundtest_00.szs": ("N_All_00",),
}

PRT1_WIDTH_SCALE = {
    "rc_pause_cmn_00.szs": ("L_Btn_00", "L_Btn_01", "L_Btn_02", "L_Btn_03", "L_Btn_04", "L_Btn_05"),
    "rc_pause_sg_00.szs": ("L_Btn_00", "L_Btn_01"),
    "rc_pause_sgounce_00.szs": ("L_Btn_00", "L_Btn_01"),
}

INNER_TX_SCALE = {
    "cm_window_00.szs": ("L_WinBtn_L", "L_WinBtn_R", "L_WinBtn_C"),
    "mn_page_dialog_catalog.szs": ("P_CourseSet_00", "L_WinBtn_L", "L_WinBtn_R", "L_WinBtn_C"),
    "mn_page_dialog_shop.szs": ("P_CourseSet_00", "L_WinBtn_L", "L_WinBtn_R", "L_WinBtn_C"),
    "rc_pause_sg_00.szs": ("L_SwitchBtnT_00", "L_SwitchBtnT_02", "L_SwitchBtnT_03"),
    "rc_pause_sgounce_00.szs": ("L_SwitchBtnT_00", "L_SwitchBtnT_02", "L_SwitchBtnT_03"),
}

EDGE_ANCHOR_PANES = {
    "rc_raceview_1p_00.szs": (
        "N_ItemBoxPos_00",
        "L_Rank_00",
        "L_LapCoin_00",
        "L_CameraPlay_03",
        "L_BtScore_00",
        "L_BtCoinCount_00",
        "L_BtKeidoroCoin_00",
    ),
    "rc_raceview_2p_ml.szs": (
        "N_ItemBoxPos_00",
        "L_Rank_00",
        "L_LapCoin_00",
        "L_CameraPlay_03",
        "N_BtScore_MlTeamPos_00",
        "L_BtCoinCount_00",
        "L_BtKeidoroCoin_00",
    ),
    "rc_raceview_4p_ml.szs": (
        "N_ItemBoxPos_00",
        "N_RankPos_00",
        "N_LapCoinPos_00",
        "L_CameraPlay_03",
        "N_BtScore_MlTeamPos_00",
        "L_BtCoinCount_00",
        "L_BtKeidoroCoin_00",
    ),
    "rc_raceview_6p_ml.szs": (
        "N_ItemBoxPos_00",
        "N_RankPos_00",
        "N_LapCoinPos_00",
        "N_BtScore_MlTeamPos_00",
        "L_BtCoinCount_00",
        "L_BtKeidoroCoin_00",
    ),
    "rc_raceview_8p_ml.szs": (
        "N_ItemBoxPos_00",
        "L_Rank_00",
        "L_LapCoin_00",
        "N_BtScore_MlTeamPos_00",
        "L_BtCoinCount_00",
        "L_BtKeidoroCoin_00",
    ),
    "rc_raceview_cmn_00.szs": (
        "L_BtTimer_Ml",
        "L_BtKeidoroWantedPos00",
        "L_BtTeamScore_00",
        "L_ShineScore_00",
    ),
    "rc_l_timer_00.szs": (
        "N_All_00",
        "L_TimerLap_00",
    ),
}


def encode_arm64_float_mov(aspect_float: float) -> tuple[str, str, str]:
    """Encodes an IEEE-754 float32 into ARM64 MOVZ W14 / MOVK W14, LSL #16 / FMOV S0, W14."""
    bits = struct.unpack("<I", struct.pack("<f", aspect_float))[0]
    low16 = bits & 0xFFFF
    high16 = (bits >> 16) & 0xFFFF
    # MOVZ W14, #low16        -> 0x5280001E | (low16 << 5)
    movz_w14 = 0x5280001E | (low16 << 5)
    # MOVK W14, #high16, LSL 16 -> 0x72A0001E | (high16 << 5)
    movk_w14 = 0x72A0001E | (high16 << 5)
    # FMOV S0, W14            -> 0x1E2701C0 (little-endian bytes: C001271E / C003271E)
    return f"{movz_w14:08X}", f"{movk_w14:08X}", "C003271E"


def write_pchtxt(dst_root: str, label: str, aspect_float: float, adjusted_ui: bool):
    """Creates exefs/4.0.1.pchtxt inside the target mod folder."""
    exefs_dir = os.path.join(dst_root, "exefs")
    os.makedirs(exefs_dir, exist_ok=True)
    pch_path = os.path.join(exefs_dir, "4.0.1.pchtxt")

    w_low, w_high, fmov = encode_arm64_float_mov(aspect_float)
    # Convert 32-bit instruction words to big-endian hex string representation used in pchtxt
    hex_low = struct.pack("<I", int(w_low, 16)).hex().upper()
    hex_high = struct.pack("<I", int(w_high, 16)).hex().upper()
    mode_tag = "Adjusted UI" if adjusted_ui else "Default HUD"

    content = (
        f"@nsobid-{NSOBID_V401}\n\n"
        f"# Mario Kart 8 Deluxe [0100152000022000] v4.0.1 - {label}\n\n"
        f"@flag print_values\n"
        f"@flag offset_shift 0x100\n\n"
        f"// {label} Aspect Ratio ({aspect_float:.6f}) - {mode_tag}\n"
        f"// Set emulator aspect ratio to \"Stretch to Window\"\n\n"
        f"@enabled\n"
        f"003CD30C {hex_low}\n"
        f"003CD310 {hex_high}\n"
        f"003CD314 {fmov}\n"
        f"@stop\n"
    )
    with open(pch_path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Created ExeFS patch ({aspect_float:.6f}): {pch_path}")


def patch_flan_stream(buf: bytearray, factor: float) -> int:
    idx = 0
    count = 0
    while True:
        idx = buf.find(b"FLAN", idx)
        if idx == -1 or idx + 0x14 > len(buf):
            break
        endian = "<" if buf[idx + 4 : idx + 6] == b"\xff\xfe" else ">"
        file_size = struct.unpack(endian + "I", buf[idx + 12 : idx + 16])[0]
        if idx + file_size <= len(buf):
            end_pos = idx + file_size
            fpos = idx + 0x14
            while True:
                fpos = buf.find(b"FLPA", fpos, end_pos)
                if fpos == -1 or fpos + 8 > end_pos:
                    break
                curve_cnt = buf[fpos + 4]
                for c in range(curve_cnt):
                    c_ptr = fpos + 8 + c * 4
                    if c_ptr + 4 > end_pos:
                        break
                    c_off = fpos + struct.unpack(endian + "I", buf[c_ptr : c_ptr + 4])[0]
                    if c_off + 0x10 > end_pos:
                        continue
                    if buf[c_off + 1] == 0x00:
                        kf_cnt = struct.unpack(endian + "H", buf[c_off + 4 : c_off + 6])[0]
                        kf_off = c_off + struct.unpack(endian + "I", buf[c_off + 0x0C : c_off + 0x10])[0]
                        for off in range(kf_off, min(end_pos - 3, kf_off + kf_cnt * 16), 4):
                            val = struct.unpack(endian + "f", buf[off : off + 4])[0]
                            if 140.0 <= abs(val) <= 700.0:
                                struct.pack_into(endian + "f", buf, off, val / factor)
                                count += 1
                fpos += 4
        idx += 4
    return count


def patch_flyt_stream(
    data: bytes,
    factor: float,
    target_panes=("RootPane",),
    edge_panes=(),
    width_panes=(),
    inner_tx_panes=(),
) -> tuple[bytes, int]:
    buf = bytearray(data)
    idx = 0
    count = 0
    while True:
        idx = buf.find(b"FLYT", idx)
        if idx == -1 or idx + 0x14 > len(buf):
            break
        endian = "<" if buf[idx + 4 : idx + 6] == b"\xff\xfe" else ">"
        hdr_size = struct.unpack(endian + "H", buf[idx + 6 : idx + 8])[0]
        file_size = struct.unpack(endian + "I", buf[idx + 12 : idx + 16])[0]
        sec_count = struct.unpack(endian + "H", buf[idx + 16 : idx + 18])[0]
        if 0x10 <= hdr_size <= 0x40 and idx + file_size <= len(buf):
            pos = idx + hdr_size
            for _ in range(sec_count):
                if pos + 8 > idx + file_size:
                    break
                tag = bytes(buf[pos : pos + 4])
                slen = struct.unpack(endian + "I", buf[pos + 4 : pos + 8])[0]
                if slen < 8 or pos + slen > idx + file_size:
                    break
                if tag in (b"pan1", b"prt1", b"pic1", b"wnd1", b"txt1") and slen >= 0x4C:
                    pname = buf[pos + 0x0C : pos + 0x24].split(b"\x00")[0].decode("ascii", errors="ignore")
                    if pname in target_panes:
                        sx = struct.unpack(endian + "f", buf[pos + 0x44 : pos + 0x48])[0]
                        struct.pack_into(endian + "f", buf, pos + 0x44, sx * factor)
                        count += 1
                    if width_panes and pname in width_panes and slen >= 0x54:
                        cur_idx = buf.find(b"N_Cursor_00", pos, pos + slen)
                        if cur_idx != -1:
                            w_off = cur_idx - 0x18
                            if w_off >= pos and w_off + 4 <= pos + slen:
                                cw = struct.unpack(endian + "f", buf[w_off : w_off + 4])[0]
                                if 400.0 <= cw <= 1200.0:
                                    struct.pack_into(endian + "f", buf, w_off, cw * factor)
                                    count += 1
                    if inner_tx_panes and pname in inner_tx_panes:
                        tx = struct.unpack(endian + "f", buf[pos + 0x2C : pos + 0x30])[0]
                        struct.pack_into(endian + "f", buf, pos + 0x2C, tx * factor)
                        count += 1
                    if edge_panes and pname in edge_panes:
                        tx = struct.unpack(endian + "f", buf[pos + 0x2C : pos + 0x30])[0]
                        struct.pack_into(endian + "f", buf, pos + 0x2C, tx / factor)
                        count += 1
                pos += slen
        idx += 4
    if edge_panes:
        count += patch_flan_stream(buf, factor)
    return bytes(buf), count


def patch_inner_szs(
    raw_bytes: bytes,
    factor: float,
    target_panes=("RootPane",),
    edge_panes=(),
    width_panes=(),
    inner_tx_panes=(),
) -> tuple[bytes, int]:
    is_yaz0 = raw_bytes[:4] == b"Yaz0"
    unpacked = bytes(oead.yaz0.decompress(raw_bytes)) if is_yaz0 else raw_bytes
    patched, cnt = patch_flyt_stream(unpacked, factor, target_panes, edge_panes, width_panes, inner_tx_panes)
    out = bytes(oead.yaz0.compress(patched, data_alignment=0, level=9)) if is_yaz0 else patched
    return out, cnt


def rebuild_sarc(src_path: str, dst_path: str, factor: float):
    with open(src_path, "rb") as f:
        raw = f.read()

    if raw[:4] == b"Yaz0":
        res, cnt = patch_inner_szs(raw, factor)
    else:
        sarc = oead.Sarc(raw)
        writer = oead.SarcWriter.from_sarc(sarc)
        writer.set_min_alignment(0x80)
        cnt = 0
        for f in sarc.get_files():
            lname = f.name.lower()
            epanes = EDGE_ANCHOR_PANES.get(lname, ())
            wpanes = PRT1_WIDTH_SCALE.get(lname, ())
            itxpanes = INNER_TX_SCALE.get(lname, ())

            if lname in CUSTOM_PANES:
                targets = CUSTOM_PANES[lname]
            elif wpanes:
                targets = ()
            elif any(k in lname for k in SKIP_KEYWORDS):
                continue
            else:
                targets = ("RootPane",)

            fdata = bytes(f.data)
            if fdata[:4] in (b"Yaz0", b"SARC"):
                new_data, c = patch_inner_szs(fdata, factor, targets, epanes, wpanes, itxpanes)
                writer.files[f.name] = new_data
                cnt += c
        _, out = writer.write()
        res = bytes(out)

    os.makedirs(os.path.dirname(os.path.abspath(dst_path)), exist_ok=True)
    with open(dst_path, "wb") as f:
        f.write(res)
    print(f"Patched ({cnt:3d} elements): {dst_path}")


def resolve_ui_source(src_arg: str) -> str:
    """Resolves the UI directory from either ./source, ./source/romfs/UI, or a direct UI folder."""
    candidates = [
        src_arg,
        os.path.join(src_arg, "romfs", "UI"),
        os.path.join(src_arg, "RomFS", "UI"),
        os.path.join(src_arg, "UI"),
    ]
    for cand in candidates:
        if os.path.isdir(os.path.join(cand, "cmn")) or os.path.isfile(os.path.join(cand, "menu.sarc")):
            return cand
    return src_arg


def parse_aspect(aspect_str: str) -> tuple[float, float, str]:
    for sep in (":", "x", "X", "/"):
        if sep in aspect_str:
            parts = aspect_str.split(sep)
            if len(parts) == 2:
                w, h = float(parts[0]), float(parts[1])
                if sep in ("x", "X"):
                    label = f"{w:g}x{h:g}"
                else:
                    label = f"{w:g}.{h:g}"
                return w, h, label
    raise ValueError(f"Invalid aspect ratio '{aspect_str}'. Use e.g. 19.5:9, 21:9, or 3440x1440.")


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    default_src = os.path.join(script_dir, "source")

    parser = argparse.ArgumentParser(
        description="Mario Kart 8 Deluxe v4.0.1 Aspect Ratio & UI Patcher"
    )
    parser.add_argument(
        "src",
        nargs="?",
        default=default_src,
        help="Path to 'source' folder (containing romfs/UI) or UI folder (default: ./source)",
    )
    parser.add_argument(
        "dst",
        nargs="?",
        default=None,
        help="Output mod folder (default: ./<aspect> [Adjusted UI] v4.0.1)",
    )
    parser.add_argument(
        "--aspect",
        default="19.5:9",
        help="Target aspect ratio or resolution, e.g. 19.5:9, 21:9, 3440x1440 (default: 19.5:9)",
    )
    parser.add_argument("--width", type=float, default=None, help="Optional target width")
    parser.add_argument("--height", type=float, default=None, help="Optional target height")
    parser.add_argument(
        "--default-hud",
        action="store_true",
        help="Only generate the ExeFS aspect ratio patch without modifying RomFS UI",
    )
    args = parser.parse_args()

    if args.width and args.height:
        w, h = args.width, args.height
        label = f"{w:g}x{h:g}"
    else:
        w, h, label = parse_aspect(args.aspect)

    aspect_float = w / h
    factor = (16.0 / 9.0) / aspect_float
    suffix = "[Default HUD]" if args.default_hud else "[Adjusted UI]"

    dst_root = args.dst if args.dst else os.path.join(script_dir, f"{label} {suffix} v4.0.1")

    print(f"Target Aspect Ratio : {label} ({aspect_float:.6f})")
    print(f"UI ScaleX Factor    : {factor:.6f}")
    print(f"Output Directory    : {dst_root}")

    # 1. Always generate exefs/4.0.1.pchtxt
    write_pchtxt(dst_root, label, aspect_float, adjusted_ui=not args.default_hud)

    if args.default_hud:
        print("Done (Default HUD mode - ExeFS patch only).")
        return

    # 2. Patch RomFS UI archives
    ui_src = resolve_ui_source(args.src)
    ui_dst = os.path.join(dst_root, "romfs", "UI")

    if os.path.isfile(ui_src):
        rebuild_sarc(ui_src, os.path.join(ui_dst, os.path.basename(ui_src)), factor)
        return

    if not os.path.isdir(ui_src):
        sys.exit(
            f"Error: Source UI directory not found at '{ui_src}'.\n"
            f"Place your dumped 'romfs/UI' folder inside './source/' or pass the source path explicitly."
        )

    cmn_src = os.path.join(ui_src, "cmn") if os.path.isdir(os.path.join(ui_src, "cmn")) else ui_src
    cmn_dst = os.path.join(ui_dst, "cmn") if os.path.isdir(os.path.join(ui_src, "cmn")) else ui_dst

    for arc in TARGET_ARCHIVES:
        src_file = os.path.join(cmn_src, arc)
        if os.path.isfile(src_file):
            rebuild_sarc(src_file, os.path.join(cmn_dst, arc), factor)
        else:
            print(f"Warning: {src_file} not found, skipped.")

    # Patch language-specific menu.sarc files across all 15 language directories
    if os.path.isdir(os.path.join(ui_src, "cmn")):
        for sub in sorted(os.listdir(ui_src)):
            if sub == "cmn":
                continue
            lang_menu = os.path.join(ui_src, sub, "menu.sarc")
            if os.path.isfile(lang_menu):
                rebuild_sarc(lang_menu, os.path.join(ui_dst, sub, "menu.sarc"), factor)

    print("Done.")


if __name__ == "__main__":
    main()
