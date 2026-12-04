package org.springframework.ai.openai.samples.helloworld;

import java.nio.charset.StandardCharsets;

import org.springframework.ai.chat.client.ChatClient;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.context.annotation.Bean;
import org.springframework.core.io.ClassPathResource;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

@SpringBootApplication
public class Application {

    public static void main(String[] args) {
        SpringApplication.run(Application.class, args);
    }

    // 中文走 JSON 请求体，Postman/Apifox 里直接输中文，绕开控制台输不进去的坑
    @RestController
    public static class ChatController {

        private final ChatClient chat;

        public ChatController(ChatClient chat) {
            this.chat = chat;
        }

        @PostMapping("/chat")
        public String chat(@RequestBody Question question) {
            return chat.prompt(question.text()).call().content();
        }

        // 结构化输出：让它直接返回对象，不是一段话
        @PostMapping("/check")
        public FeeCheck check(@RequestBody Question question) {
            return chat.prompt(question.text()).call().entity(FeeCheck.class);
        }

        // 请求体是个 JSON 对象，text 字段收中文问题
        public record Question(String text) {}

        // 让模型填的字段：能不能报 / 能报多少 / 理由 / 依据哪条
        public record FeeCheck(
                boolean reimbursable,
                int maxAmount,
                String reason,
                String clause
        ) {}
    }

    // 启动时读文档，整段塞进 system prompt，造好带文档的 ChatClient
    @Bean
    ChatClient docChat(ChatClient.Builder builder) throws Exception {
        var resource = new ClassPathResource("reimbursement-policy.md");
        String doc = resource.getContentAsString(StandardCharsets.UTF_8);

        String systemPrompt = "你是业务文档助手，只根据下面的文档回答问题。"
                + "文档里没有的内容，直接说『文档里没写』，不要自己编。\n\n"
                + "=== 文档开始 ===\n" + doc + "\n=== 文档结束 ===";

        return builder.defaultSystem(systemPrompt).build();
    }
}
