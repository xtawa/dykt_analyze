#!/bin/bash
# 重打包签名所有修复后的 APK
# 策略: 复制原 APK -> 删除 META-INF(旧签名) -> 替换 app-service.js -> zipalign -> apksigner 签名
set -e
cd /workspace/work

BT=tools/android-14
SDK=tools/sdk
ANDROID_JAR=$SDK/platforms/android-30/android.jar
KEYSTORE=debugtest/debug.keystore
KS_PASS=android
KS_ALIAS=androiddebugkey

mkdir -p signed

# 6 个子应用
declare -A APPS=(
  [dyxxjsub]="com.dykt.dyxxjsub"
  [dyxxjtk]="com.dykt.dyxxjtk"
  [dyxxjtbk]="com.dykt.dyxxjtbk"
  [xcxxj]="com.dykt.xcxxj"
  [yukeban]="com.dykt.yukeban"
  [holidaysprint]="com.dykt.holidaysprint"
)

for name in "${!APPS[@]}"; do
  pkg=${APPS[$name]}
  src_apk="subapps/${name}.apk"
  ex_dir="subapps/ex_${name}"
  out_apk="signed/${name}-debug-patched.apk"
  tmp_apk="signed/tmp-${name}.apk"

  echo "===== 重打包 $name ($pkg) ====="

  # 1) 复制原 APK 并删除旧签名
  cp "$src_apk" "$tmp_apk"
  zip -q -d "$tmp_apk" "META-INF/*" 2>/dev/null || true

  # 2) 找到 www 目录里的 app-service.js 并替换
  www_js=$(find "$ex_dir" -path "*www/app-service.js" | head -1)
  if [ -z "$www_js" ]; then
    echo "[FAIL] $name: 未找到 app-service.js"; continue
  fi
  # APK 内的相对路径
  rel_path=${www_js#$ex_dir/}
  echo "  替换: $rel_path"

  # 3) 把修改后的 app-service.js 加入 APK
  cd "$ex_dir"
  zip -q -j "$OLDPWD/$tmp_apk" "$rel_path"
  # 注意: -j 去掉路径, 需用完整路径模式
  cd "$OLDPWD"

  # 重新用正确方式: 更新 APK 内的指定路径文件
  cp "$src_apk" "$tmp_apk"
  zip -q -d "$tmp_apk" "META-INF/*" 2>/dev/null || true
  # 用 zip -j 会丢失目录结构, 改用 cd 到 ex_dir 后 zip
  (cd "$ex_dir" && zip -q "$OLDPWD/$tmp_apk" "$rel_path")

  # 4) zipalign
  "$BT/zipalign" -f 4 "$tmp_apk" "${tmp_apk%.apk}-aligned.apk"

  # 5) 签名
  "$BT/apksigner" sign \
    --ks "$KEYSTORE" --ks-pass pass:"$KS_PASS" --key-pass pass:"$KS_PASS" \
    --ks-key-alias "$KS_ALIAS" \
    --out "$out_apk" "${tmp_apk%.apk}-aligned.apk" 2>&1 | grep -v WARNING | tail -1

  # 6) 验证
  "$BT/apksigner" verify --print-signature "$out_apk" 2>&1 | grep -E "Number of signers|SHA-256" | head -1

  # 清理临时
  rm -f "$tmp_apk" "${tmp_apk%.apk}-aligned.apk"
  echo "  -> $out_apk ($(ls -la "$out_apk" | awk '{print $5}') bytes)"
  echo ""
done

# 主应用 (360加固, 只替换 www 资源, 保留原签名会失效, 需重签)
echo "===== 重打包 主应用 com.dykt.dyxxj (360加固) ====="
src_penc="/workspace/com.dykt.dyxxj.analysis-lite.penc"
out_apk="signed/dykt-main-debug-patched.apk"
tmp_apk="signed/tmp-main.apk"
cp "$src_penc" "$tmp_apk"
zip -q -d "$tmp_apk" "META-INF/*" 2>/dev/null || true
www_js=$(find apk_extracted -path "*www/app-service.js" | head -1)
rel_path=${www_js#apk_extracted/}
echo "  替换: $rel_path"
(cd apk_extracted && zip -q "$OLDPWD/$tmp_apk" "$rel_path")
"$BT/zipalign" -f 4 "$tmp_apk" "${tmp_apk%.apk}-aligned.apk"
"$BT/apksigner" sign \
  --ks "$KEYSTORE" --ks-pass pass:"$KS_PASS" --key-pass pass:"$KS_PASS" \
  --ks-key-alias "$KS_ALIAS" \
  --out "$out_apk" "${tmp_apk%.apk}-aligned.apk" 2>&1 | grep -v WARNING | tail -1
rm -f "$tmp_apk" "${tmp_apk%.apk}-aligned.apk"
echo "  -> $out_apk ($(ls -la "$out_apk" | awk '{print $5}') bytes)"

echo ""
echo "===== 全部完成 ====="
ls -la signed/