# SKY终身学习

英语跟读工具（网页版，可添加到手机主屏幕）。

- `site/`：网页成品。服务器每 5 分钟同步一次这个目录
- `src/page.html`：场景、对话、词汇和页面
- 改完内容后，在 `src/` 下依次运行 `node jobs.js`、`python3 gen.py 0 1`（生成新语音）、`python3 build.py`（生成 `site/`）

语音由 Kokoro 模型合成。请不要在这里放密码、客户资料或业务数据。
