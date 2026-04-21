import re
from openai import OpenAI

# 配置 DeepSeek API
DEEPSEEK_API_KEY = "sk-256ee0141214411db3046b4361bbbabd"  # 替换成你的真实密钥

client = OpenAI(
    api_key=DEEPSEEK_API_KEY,
    base_url="https://api.deepseek.com"
)

# 传统规则快速预判（不花钱，先过滤明显攻击）
def quick_rule_check(log_line):
    patterns = [
        (r"('|\%27).*('|\%27)", "SQL注入"),
        (r"<script|javascript:", "XSS跨站脚本"),
        (r"\.\./|etc/passwd", "路径遍历攻击"),
        (r"union.*select", "SQL注入"),
        (r"sleep\(|benchmark\(", "SQL注入"),
    ]
    for pattern, name in patterns:
        if re.search(pattern, log_line, re.IGNORECASE):
            return name
    return None

# 调用大模型分析
def ai_analyze(log_line):
    prompt = f"""
你是一个网络安全分析专家。请分析下面这条Web访问日志，判断是否存在攻击行为。

日志内容：
{log_line}

请按以下格式输出：
【结论】安全/攻击
【攻击类型】（如果安全则写"无"）
【攻击载荷】（如果安全则写"无"）
【处置建议】（如果安全则写"无需处理"）

示例输出：
【结论】攻击
【攻击类型】SQL注入
【攻击载荷】' OR '1'='1
【处置建议】封禁源IP 192.168.1.100
"""
    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"API调用失败: {e}"

# 主程序（命令行版本）
def main():
    print("=" * 50)
    print("LogAI - Web日志智能分析工具")
    print("=" * 50)
    
    while True:
        print("\n请输入要分析的日志（输入 q 退出）：")
        log_line = input("> ")
        
        if log_line.lower() == 'q':
            print("退出程序")
            break
        
        if not log_line.strip():
            print("日志内容不能为空")
            continue
        
        # 规则预判
        rule_result = quick_rule_check(log_line)
        if rule_result:
            print(f"\n⚡ 规则预判：疑似 {rule_result}，正在调用AI确认...")
        else:
            print("\n🤖 规则未命中，正在调用AI分析...")
        
        # AI分析
        ai_result = ai_analyze(log_line)
        print("\n" + "=" * 50)
        print("AI分析结果：")
        print(ai_result)
        print("=" * 50)

if __name__ == "__main__":
    main()