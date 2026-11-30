# Security reports and responsible review

MCP-for-Stata is built for Stata users. Security reports deserve careful attention, and a thorough assessment requires evidence: the affected version, configuration, access assumptions, reproducible steps, observed behavior, and concrete impact. A report that points to a potentially concerning pattern without establishing these facts may be a starting point for investigation, but it does not by itself prove a vulnerability. High-volume reporting and AI-generated claims cannot replace human verification or familiarity with the software's actual workflows.

We take every security report that reflects genuine effort seriously, but that does not mean this project should be inundated with bulk-generated junk. Recently, the project and my inbox have received numerous low-quality, AI-generated reports that provide no meaningful security findings. I will list representative reports and the corresponding GitHub accounts at the [end of this document](#landfill).

We assess substantiated findings based on the evidence, document confirmed issues, and improve protections when warranted. We expect reporters to verify their claims and explain the attack assumptions rather than present a configuration option or a theoretical possibility as a complete security finding. As with all contributions, reporters must have used Stata at some point. See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md) for submission requirements.

## How to write a good security report for this project

1. You must have personally used the project and be able to reproduce the issue reliably in a real-world environment.
2. You must be able to set up the reproduction environment from scratch without AI assistance.
3. Consider the potential security issue from a user's perspective.

---

# 安全报告与负责任的审查

MCP-for-Stata 是为 Stata 用户打造的项目。安全报告值得认真对待，而认真的评估离不开证据：受影响的版本、配置、访问前提、可复现的步骤、观察到的行为以及具体影响。如果一份报告只是指出了某个看起来可能有风险的模式，却没有说明这些事实，那么它可以作为调查的起点，但本身并不能证明存在漏洞。大量提交报告和 AI 生成的判断，都不能代替人工验证和对软件实际使用流程的了解。

我们会认真地对待每一份有付出的安全报告，但这不意味着可以批量向该项目投递“垃圾”。近来，该项目及我的邮箱收到了大量的由 AI 批量生产出来的粗制滥造的无实际意义的垃圾报告，典型地垃圾报告和相应的 GitHub 账号我会列在[该文件的最后](#landfill)。

我们会根据证据评估有充分依据的发现，记录已确认的问题，并在必要时改进防护。我们要求报告者验证自己的判断并说明攻击前提，而不是把某个配置选项或理论上的可能性当作完整的安全发现。与其他贡献一样，安全报告者必须曾经使用过 Stata。提交要求详见 [CONTRIBUTING.md](CONTRIBUTING.md) 和 [SECURITY.md](SECURITY.md)。

## 如何为该项目写一份好的安全报告
1. 必须亲自使用过该项目，并在真实的环境中能稳定复现出问题
2. 在没有 AI 辅助的情况下能从零搭建出复现环境
3. 以一个用户的身份去看待潜在的安全问题

# Landfill
> Only Typical Cases

## 2026-11-30
https://github.com/SepineTam/mcp-for-stata/security/advisories/GHSA-75mq-68qf-xhw5

### Information
Title: MCP server with zero authentication — unauthenticated Stata command execution

Reporter: [@gosusnkr](https://github.com/gosusnkr)

All content:
```markdown
Description
MCP server supports --transport http/--transport sse with zero auth. Combined with IS_GUARD=false → full OS command execution.
```

### Comment
Have you actually used it? Or you even a Stata user?

We **DO NOT** accept reports from users who, without having actually used the product, simply run an AI tool over the codebase and—without any further thought—flag something that merely *looks* like an issue. 
It was a waste of my time and it is an irresponsible report!!!

As a Stata user, NOBODY use `-t http/sse` to use it, all of them are use it in stdio mode with `uvx stata-mcp`. Sorry, this may hurt your feelings, but it should. OMG, I actually took a rat-like cybersecurity **expert** seriously in the middle of their mass production of garbage.
AND, Stata is a locally installed science statistical software, it is running on my local device, could you explain what purpose authentication would serve here? Perhaps today’s sunspot activity will end up exposing my internal HTTP service to the public internet? 

Also, I reviewed your GitHub profile and noticed that you have submitted security issues across numerous projects. Let me give you the benefit of the doubt and assume, as a null hypothesis, that you spend every waking moment reviewing code, without eating or drinking. But seriously, does that volume of work seem remotely realistic to you?

If you can genuinely review that much code in such a limited amount of time, you must be Superman. My dear hero, go save the world. 

I think that, quantity is not a substitute for quality, and automation is not a substitute for expertise. And the ability to generate security reports appears to have scaled considerably faster than the ability to verify them. YOU and the YOUS are waste the vigor of us. 

### Attitude
Using AI to churn out junk here is a waste of both emotion and time to me. 

