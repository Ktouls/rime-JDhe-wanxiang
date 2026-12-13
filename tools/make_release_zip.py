#!/usr/bin/env python3
"""按仓库当前内容重建 v9.3 手机端通用发布包。

通用版（main 分支）：方案自包含 radical_pinyin，不含 CyIME 专属文件，
附 clients/ 各端字体补丁。此脚本只打通用包。

注意：jde-9.3.zip 是 **CyIME 专用包**，内容来自 cyime 分支
（含 xime.custom.yaml、README_CyIME.md、fonts/xime.custom.snippet.yaml），
请用 cyime 分支的 make_release_zip.py 打包，不要用本脚本打出同名通用包。

输出：
    JDhe-mobile-v9.3.zip → JDhe-mobile-v9.3/
"""
import os
import sys
import zipfile

REPO = "/workspace/rime-JDhe-wanxiang"
FILES = [
    "README.md",
    "jde.schema.yaml",
    "jde_fixed.schema.yaml",
    "jde_fixed.dict.yaml",
    "jde_extra.dict.yaml",
    "jde_extra.schema.yaml",
    "jdh_sentence.schema.yaml",
    "jdh_sentence.dict.yaml",
    "jde_quick.dict.yaml",
    "jde_quick.schema.yaml",
    "jde_pinyin.schema.yaml",
    "jde.dict.yaml",
    "radical_pinyin.schema.yaml",
    "radical_pinyin.dict.yaml",
    "cn_dicts/jde/jde.dict.yaml",
    "cn_dicts/jde/jde_ext.dict.yaml",
    "cn_dicts/my_user.dict.yaml",
    "cn_dicts/pinyin/41448.dict.yaml",
    "cn_dicts/pinyin/8105.dict.yaml",
    "cn_dicts/pinyin/base.dict.yaml",
    "cn_dicts/pinyin/moe.dict.yaml",
    "cn_dicts/pinyin/tencent.dict.yaml",
    "cn_dicts/pinyin/words.dict.yaml",
    "cn_dicts/pinyin/jde_quick.dict.yaml",  # jdh_sentence 整句词库依赖
    "lua/chaifen_toggle.lua",
    "lua/english_spacing.lua",
    "lua/english_split.lua",
    "lua/en_freq.lua",
    "lua/moran.lua",
    "lua/moran_express_translator.lua",
    "lua/moran_hint_filter.lua",
    "lua/moran_ijrq_filter.lua",
    "lua/moran_pin.lua",
    "lua/moran_reorder_filter.lua",
    "lua/zrmdb.txt",
    "lua/wanxiang/wanxiang.lua",
    "lua/wanxiang/userdb.lua",
    "lua/wanxiang/user_predict.lua",
    "opencc/jdh_cf.json",
    "opencc/jdh_cf.ocd2",
    "fonts/ChaiPUA.ttf",
    "clients/README.md",
    "clients/trime.custom.yaml",
    "clients/xime.custom.yaml",
    "cn_dicts/wanxiang/wanxiang_extra.dict.yaml",
    "cn_dicts/wanxiang/wanxiang_a.dict.yaml",
    "cn_dicts/wanxiang/wanxiang_b.dict.yaml",
    "cn_dicts/wanxiang/wanxiang_c.dict.yaml",
    "cn_dicts/wanxiang/wanxiang_d.dict.yaml",
    "hot_words.dict.yaml",
    "english.dict.yaml",
    "english.schema.yaml",
    # 中英混输（jde.schema 引用 melt_eng，缺这些会导致部署报缺失）
    "melt_eng.dict.yaml",
    "melt_eng.schema.yaml",
    "en_dicts/en.dict.yaml",
    "en_dicts/en_ext.dict.yaml",
]

PACKAGES = [
    ("JDhe-wanxiang-v9.3.zip", "JDhe-wanxiang-v9.3"),
]


def main():
    outdir = sys.argv[1] if len(sys.argv) > 1 else "/workspace"
    missing = [f for f in FILES if not os.path.isfile(os.path.join(REPO, f))]
    if missing:
        raise SystemExit("仓库缺少文件: " + str(missing))

    for name, top in PACKAGES:
        path = os.path.join(outdir, name)
        if os.path.exists(path):
            os.remove(path)
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for rel in FILES:
                src = os.path.join(REPO, rel)
                z.write(src, top + "/" + rel)
        print(f"{name}: {os.path.getsize(path)} bytes, {len(FILES)} 条目")

        # 立即校验要点
        with zipfile.ZipFile(path) as z:
            data = z.read(top + "/cn_dicts/jde/jde.dict.yaml").decode("utf-8", "replace")
            ok = "\n①\toyy\n" in data or data.startswith("①\toyy\n")
            print(f"   含『①\\toyy』= {ok}")
            if not ok:
                raise SystemExit("打包结果缺少 oyy 的 ①，中止")
            # 通用版必须自带 radical_pinyin
            for rel in ("radical_pinyin.schema.yaml", "radical_pinyin.dict.yaml"):
                assert z.read(top + "/" + rel), rel


def print_model_hint():
    print("\n" + "=" * 60)
    print("提示：整句语法模型 wanxiang-lts-zh-hans.gram (366MB) 未包含在 zip 中。")
    print("如需整句智能，请在 Release 页面单独下载，放到 Rime 用户目录根目录：")
    print("  https://github.com/Ktouls/rime-JDhe-wanxiang/releases/download/v9.3/wanxiang-lts-zh-hans.gram")
    print("放好后重新部署。没有它不影响其它功能。")
    print("=" * 60)


if __name__ == "__main__":
    main()
    print_model_hint()
