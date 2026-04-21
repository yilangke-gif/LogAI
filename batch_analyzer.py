import re
import json
import pandas as pd
from collections import Counter
from datetime import datetime
from openai import OpenAI

# ========== 配置 ==========
DEEPSEEK_API_KEY = "sk-256ee0141214411db3046b4361bbbabd"  # 替换成你的真实密钥

client = OpenAI(
    api_key=DEEPSEEK_API_KEY,
    base_url="https://api.deepseek.com"
)

# ========== 缓存机制（先写框架，增强二会完善）==========
cache = {}

# ========== 规则检测 ==========
def quick_rule_check(log_line):
    patterns = [
        (r"('|\%27).*('|\%27)", "SQL注入"),
        (r"<script|javascript:", "XSS跨站脚本"),
        (r"\.\./|etc/passwd", "路径遍历攻击"),
        (r"union.*select", "SQL注入"),
        (r"sleep\(|benchmark\(", "SQL注入"),
        (r"\.env|\.git", "敏感文件探测"),
    ]
    for pattern, name in patterns:
        if re.search(pattern, log_line, re.IGNORECASE):
            return name
    return None

# ========== AI分析 ==========
def ai_analyze(log_line):
    # 检查缓存
    if log_line in cache:
        print(f"  [缓存命中]")
        return cache[log_line]
    
    prompt = f"""
分析以下Web日志，只返回JSON格式，不要有其他内容：
{{
    "is_attack": true/false,
    "attack_type": "攻击类型或null",
    "reason": "简短理由"
}}

日志：{log_line}
"""
    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1
        )
        result = response.choices[0].message.content
        # 存入缓存
        cache[log_line] = result
        return result
    except Exception as e:
        error_result = f'{{"is_attack": false, "attack_type": null, "reason": "API错误: {str(e)}"}}'
        cache[log_line] = error_result
        return error_result

# ========== 批量分析主函数 ==========
def batch_analyze(log_file_path, output_file=None):
    print(f"\n{'='*60}")
    print(f"开始分析日志文件: {log_file_path}")
    print(f"{'='*60}\n")
    
    # 读取日志
    with open(log_file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # 过滤空行和注释行
    lines = [l.strip() for l in lines if l.strip() and not l.startswith('#')]
    
    results = []
    attack_types = []
    
    for idx, line in enumerate(lines, 1):
        print(f"[{idx}/{len(lines)}] 分析中...")
        
        # 规则预判
        rule_hit = quick_rule_check(line)
        
        # AI分析
        ai_json = ai_analyze(line)
        
        # 解析AI返回的JSON
        try:
            # 提取JSON部分（处理可能的多余内容）
            import json as json_lib
            start = ai_json.find('{')
            end = ai_json.rfind('}') + 1
            if start != -1 and end != 0:
                ai_data = json_lib.loads(ai_json[start:end])
            else:
                ai_data = {"is_attack": False, "attack_type": None, "reason": "解析失败"}
        except:
            ai_data = {"is_attack": False, "attack_type": None, "reason": "解析失败"}
        
        # 记录结果
        result = {
            "line_num": idx,
            "log": line[:200] + "..." if len(line) > 200 else line,
            "rule_hit": rule_hit,
            "is_attack": ai_data.get("is_attack", False),
            "attack_type": ai_data.get("attack_type") or rule_hit,
            "reason": ai_data.get("reason", ""),
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        results.append(result)
        
        if result["attack_type"]:
            attack_types.append(result["attack_type"])
        
        # 实时输出
        status = "🚨 攻击" if result["is_attack"] else "✅ 正常"
        print(f"  {status} | {result['attack_type'] or '无'} | {result['reason'][:50]}")
    
    # ========== 生成统计报告 ==========
    df = pd.DataFrame(results)
    
    # 攻击类型统计
    attack_counts = Counter(attack_types)
    
    # 整体统计
    total = len(results)
    attack_count = sum(1 for r in results if r["is_attack"])
    
    report = f"""
{'='*60}
                    批量分析报告
{'='*60}

【基本信息】
分析时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
日志文件: {log_file_path}
总日志条数: {total}
攻击日志数: {attack_count} ({attack_count/total*100:.1f}%)
正常日志数: {total - attack_count} ({(total-attack_count)/total*100:.1f}%)

【攻击类型分布】
"""
    for attack_type, count in attack_counts.most_common():
        report += f"  - {attack_type}: {count} 次 ({count/attack_count*100:.1f}%)\n" if attack_count > 0 else f"  - {attack_type}: {count} 次\n"
    
    report += f"""
【详细结果】
"""
    
    # 只显示攻击日志的详细信息
    attack_logs = [r for r in results if r["is_attack"]]
    for r in attack_logs[:10]:  # 最多显示10条
        report += f"""
  [{r['line_num']}] {r['attack_type']}
      日志: {r['log'][:100]}...
      原因: {r['reason']}
"""
    
    if len(attack_logs) > 10:
        report += f"\n  ... 还有 {len(attack_logs) - 10} 条攻击日志未显示\n"
    
    report += f"\n{'='*60}\n"
    
    print(report)
    
    # 保存报告
    if output_file is None:
        output_file = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(report)
    
    # 同时保存CSV格式
    csv_file = output_file.replace('.txt', '.csv')
    df.to_csv(csv_file, index=False, encoding='utf-8-sig')
    
    print(f"📄 文本报告已保存: {output_file}")
    print(f"📊 CSV报告已保存: {csv_file}")
    
    return results, report

# ========== 命令行入口 ==========
if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        log_file = sys.argv[1]
    else:
        log_file = "sample.log"
    
    batch_analyze(log_file)
# 保存缓存到文件
def save_cache():
    with open('cache.json', 'w', encoding='utf-8') as f:
        json.dump(cache, f, ensure_ascii=False, indent=2)

# 加载缓存文件
def load_cache():
    global cache
    try:
        with open('cache.json', 'r', encoding='utf-8') as f:
            cache = json.load(f)
        print(f"加载了 {len(cache)} 条缓存")
    except FileNotFoundError:
        print("无历史缓存，从头开始")

# 在 main 开头调用 load_cache()
# 在分析结束后调用 save_cache()