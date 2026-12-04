# 业务文档问答 Demo（Spring AI）

把一份业务文档（markdown）整段塞进 ChatClient 的 system prompt，提供一个 HTTP 接口用中文问答，再配一个简单网页界面。

配套博文：《业务文档问答：把一份规范塞进 ChatClient，它就能答新人问题了吗》

## 跑起来是什么样

浏览器打开 `http://localhost:8080/`，输入中文问题，点发送。文档里有的照着答，文档里没写的直接回「文档里没写」，不瞎编。

## 版本

- Spring Boot **4.1.1**
- Spring AI **2.0.0**
- JDK **17+**

## 跑法

1. 设置火山方舟 Coding Plan 的**专属** API Key（别写进配置文件、别提交到 Git）：

   ```bash
   # macOS / Linux
   export ARK_API_KEY=你的codingplan专属key

   # Windows CMD
   set ARK_API_KEY=你的codingplan专属key

   # Windows PowerShell
   $env:ARK_API_KEY="你的codingplan专属key"
   ```

2. 准备配置（`application.yaml` 已在 `.gitignore` 里，需要自己建）：

   ```bash
   cp src/main/resources/application.yaml.example src/main/resources/application.yaml
   ```

   然后填上你的 key（或直接用上面那个环境变量）。

3. 编译并运行（用项目自带的 wrapper，全局 mvn 3.6.0 太旧，Boot 4.1.1 要求 3.6.3+）：

   ```bash
   # macOS / Linux
   ./mvnw spring-boot:run

   # Windows
   mvnw.cmd spring-boot:run
   ```

4. 浏览器打开 `http://localhost:8080/`。

## 项目结构

```
src/main/java/.../Application.java     docChat（读文档造 ChatClient）+ POST /chat 接口
src/main/resources/reimbursement-policy.md   示例业务文档（差旅报销规范）
src/main/resources/static/index.html         问答页面
src/main/resources/application.yaml.example 配置模板
client/                                      早期用 Python 写的客户端（已不再使用，留个记录）
```

## 关键点

- **同源**：页面放 `static/` 由 Spring Boot 自己发，跟 `/chat` 同一端口，`fetch` 直接调，不用配 CORS、不用另起服务。
- **不改文档结构**：整段塞进 system prompt，不切块、不建向量库。文档大了塞不下，是下一版的事。
- **中文输入**：控制台敲中文在 Windows 上容易出问题，改走 HTTP 请求体，中文直接传。

## 两个坑

1. **base-url 别写成 `/api/v3`**——那个不消耗 Coding Plan 额度，会额外计费。要用 `/api/coding/v3`。
2. **属性名是 `chat.model`**，不是 `chat.options.model`（后者是 Spring AI 1.x 写法，2.0 改了）。
