package com.dykt.debugtest;

import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageInfo;
import android.content.pm.PackageManager;
import android.os.Bundle;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.LinkedHashMap;
import java.util.Locale;
import java.util.Map;

/**
 * 调试面板触发器主界面.
 *
 * 功能:
 *   1. 列出所有已安装的目标应用 (主应用 + 6 子应用), 显示安装状态
 *   2. 点击应用名 -> 发送广播 com.dykt.debugtest.TRIGGER_DEBUG 触发其调试面板
 *   3. 显示当日调试密码 (YYYYMMDD@各位数字和), 便于调试入口密码校验
 *   4. 底部按钮: 广播触发所有已安装目标应用
 *
 * 对应 patch: 各子应用 app-service.js 末尾注入的 BroadcastReceiver 监听本广播.
 */
public class MainActivity extends Activity {

    /** 广播 action: 各子应用 patch 后监听此 action */
    private static final String ACTION_TRIGGER_DEBUG = "com.dykt.debugtest.TRIGGER_DEBUG";

    /** 目标应用清单: 包名 -> 显示名 */
    private static final Map<String, String> TARGETS = new LinkedHashMap<>();
    static {
        TARGETS.put("com.dykt.dyxxj", "清北道远 (主应用)");
        TARGETS.put("com.dykt.dyxxjsub", "高中精品课 (kc)");
        TARGETS.put("com.dykt.dyxxjtk", "考点专项训练 (tk)");
        TARGETS.put("com.dykt.dyxxjtbk", "清北道远同步课 (tbk)");
        TARGETS.put("com.dykt.xcxxj", "清北道远视频课 (xc)");
        TARGETS.put("com.dykt.yukeban", "初升高预科 (ykb)");
        TARGETS.put("com.dykt.holidaysprint", "高中假期冲刺 (ccb)");
    }

    private LinearLayout listContainer;
    private TextView statusText;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        ScrollView scroll = new ScrollView(this);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(32, 32, 32, 32);

        // 标题
        TextView title = new TextView(this);
        title.setText("调试面板触发器\ncom.dykt.debugtest");
        title.setTextSize(18);
        title.setGravity(Gravity.CENTER);
        title.setPadding(0, 0, 0, 24);
        root.addView(title);

        // 当日密码提示
        TextView pwdHint = new TextView(this);
        pwdHint.setText("今日调试密码: " + todayPassword() + "\n(YYYYMMDD@各位数字和)");
        pwdHint.setTextSize(13);
        pwdHint.setPadding(0, 0, 0, 24);
        root.addView(pwdHint);

        // 说明
        TextView hint = new TextView(this);
        hint.setText("点击下方应用名发送广播触发其调试面板.\n目标应用需已安装修复版(含patch).\n若应用未在前台, 需先启动它.");
        hint.setTextSize(12);
        hint.setPadding(0, 0, 0, 16);
        root.addView(hint);

        // 应用列表
        listContainer = new LinearLayout(this);
        listContainer.setOrientation(LinearLayout.VERTICAL);
        root.addView(listContainer);

        // 状态
        statusText = new TextView(this);
        statusText.setPadding(0, 24, 0, 0);
        statusText.setTextSize(12);
        root.addView(statusText);

        // 全部触发按钮
        Button btnAll = new Button(this);
        btnAll.setText("触发所有已安装应用");
        btnAll.setOnClickListener(v -> triggerAll());
        LinearLayout.LayoutParams bp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.WRAP_CONTENT);
        bp.topMargin = 24;
        root.addView(btnAll, bp);

        scroll.addView(root);
        setContentView(scroll);

        refreshList();
    }

    @Override
    protected void onResume() {
        super.onResume();
        refreshList();
    }

    /** 刷新应用列表 */
    private void refreshList() {
        listContainer.removeAllViews();
        PackageManager pm = getPackageManager();
        int installed = 0;
        for (Map.Entry<String, String> e : TARGETS.entrySet()) {
            final String pkg = e.getKey();
            String name = e.getValue();
            boolean isInstalled = isPackageInstalled(pkg);
            if (isInstalled) installed++;

            Button btn = new Button(this);
            btn.setText(name + "\n" + pkg + (isInstalled ? "  [已安装]" : "  [未安装]"));
            btn.setEnabled(isInstalled);
            btn.setGravity(Gravity.START | Gravity.CENTER_VERTICAL);
            btn.setPadding(24, 24, 24, 24);
            btn.setOnClickListener(v -> triggerDebug(pkg, name));
            listContainer.addView(btn);
        }
        statusText.setText("已安装: " + installed + "/" + TARGETS.size());
    }

    /** 发送广播触发指定应用的调试面板 */
    private void triggerDebug(String pkg, String name) {
        try {
            Intent intent = new Intent(ACTION_TRIGGER_DEBUG);
            intent.setPackage(pkg); // 定向广播, 只发给该应用
            intent.putExtra("from", "com.dykt.debugtest");
            intent.putExtra("timestamp", System.currentTimeMillis());
            sendBroadcast(intent);
            toast("已发送广播到 " + name + "\n" + pkg);
            statusText.setText("已触发: " + name);
        } catch (Exception ex) {
            toast("触发失败: " + ex.getMessage());
        }
    }

    /** 触发所有已安装应用 */
    private void triggerAll() {
        int count = 0;
        for (Map.Entry<String, String> e : TARGETS.entrySet()) {
            String pkg = e.getKey();
            if (isPackageInstalled(pkg)) {
                try {
                    Intent intent = new Intent(ACTION_TRIGGER_DEBUG);
                    intent.setPackage(pkg);
                    sendBroadcast(intent);
                    count++;
                } catch (Exception ignored) {}
            }
        }
        toast("已向 " + count + " 个应用发送广播");
        statusText.setText("批量触发完成: " + count + " 个应用");
    }

    private boolean isPackageInstalled(String pkg) {
        try {
            PackageInfo pi = getPackageManager().getPackageInfo(pkg, 0);
            return pi != null;
        } catch (PackageManager.NameNotFoundException e) {
            return false;
        }
    }

    /** 计算当日调试密码: YYYYMMDD@各位数字和 */
    private String todayPassword() {
        SimpleDateFormat sdf = new SimpleDateFormat("yyyyMMdd", Locale.getDefault());
        String ymd = sdf.format(new Date());
        int sum = 0;
        for (int i = 0; i < ymd.length(); i++) {
            sum += Character.getNumericValue(ymd.charAt(i));
        }
        return ymd + "@" + sum;
    }

    private void toast(String msg) {
        Toast.makeText(this, msg, Toast.LENGTH_LONG).show();
    }
}
