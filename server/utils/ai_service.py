# -*- coding: utf-8 -*-
"""
AI大模型服务
调用通义千问(qwen-turbo)进行智能分析
支持普通调用和SSE流式调用
"""
import requests
import json
from config import Config


# ==================== 默认系统提示词 ====================
DEFAULT_SYSTEM_PROMPT = "你是一个专业的区块链和AI Agent系统分析专家，请根据提供的数据进行专业分析。"


def _build_headers(stream=False):
    """构建请求头"""
    headers = {
        'Authorization': f'Bearer {Config.AI_API_KEY}',
        'Content-Type': 'application/json'
    }
    if stream:
        headers['X-DashScope-SSE'] = 'enable'
    return headers


def _build_payload(prompt, system_prompt=None, stream=False):
    """构建请求体"""
    if not system_prompt:
        system_prompt = DEFAULT_SYSTEM_PROMPT
    payload = {
        'model': Config.AI_MODEL,
        'input': {
            'messages': [
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': prompt}
            ]
        },
        'parameters': {
            'result_format': 'message',
            'temperature': 0.7,
            'max_tokens': 2000
        }
    }
    if stream:
        payload['parameters']['incremental_output'] = True
    return payload


def _extract_content(result):
    """从API响应中提取文本内容"""
    if 'output' in result and 'choices' in result['output']:
        return result['output']['choices'][0]['message']['content']
    elif 'output' in result and 'text' in result['output']:
        return result['output']['text']
    return json.dumps(result, ensure_ascii=False)


def ai_analyze(prompt, system_prompt=None):
    """
    调用通义千问大模型进行AI分析（非流式，一次性返回）
    :param prompt: 用户提问内容
    :param system_prompt: 系统提示词（可选）
    :return: AI回复内容
    """
    try:
        response = requests.post(
            Config.AI_API_URL,
            headers=_build_headers(stream=False),
            json=_build_payload(prompt, system_prompt, stream=False),
            timeout=60
        )

        if response.status_code == 200:
            return _extract_content(response.json())
        else:
            return f"AI分析请求失败，状态码：{response.status_code}，响应：{response.text}"
    except requests.exceptions.Timeout:
        return "AI分析请求超时，请稍后重试"
    except Exception as e:
        return f"AI分析出错：{str(e)}"


def ai_analyze_stream(prompt, system_prompt=None):
    """
    调用通义千问大模型进行AI分析（真正的SSE流式输出）
    使用 DashScope SSE 协议，逐步 yield 文本片段。
    :param prompt: 用户提问内容
    :param system_prompt: 系统提示词（可选）
    :yields: 文本片段字符串
    """
    try:
        response = requests.post(
            Config.AI_API_URL,
            headers=_build_headers(stream=True),
            json=_build_payload(prompt, system_prompt, stream=True),
            stream=True,
            timeout=120
        )

        if response.status_code != 200:
            yield f"AI分析请求失败，状态码：{response.status_code}"
            return

        # 解析DashScope SSE事件流
        buffer = ''
        for raw_line in response.iter_lines(decode_unicode=True):
            if raw_line is None:
                continue
            line = raw_line.strip() if isinstance(raw_line, str) else raw_line.decode('utf-8').strip()
            if not line:
                # 空行表示一个事件结束，处理buffer
                if buffer:
                    try:
                        data = json.loads(buffer)
                        content = _extract_content(data)
                        if content:
                            yield content
                    except (json.JSONDecodeError, KeyError, IndexError):
                        pass
                    buffer = ''
                continue

            if line.startswith('data:'):
                buffer = line[5:].strip()
            elif line.startswith(':'):
                # SSE 注释行（如 :HTTP_STATUS/200），跳过
                continue
            elif line.startswith('id:') or line.startswith('event:'):
                # 事件ID/事件名行，跳过
                continue

        # 处理最后可能残留的buffer
        if buffer:
            try:
                data = json.loads(buffer)
                content = _extract_content(data)
                if content:
                    yield content
            except (json.JSONDecodeError, KeyError, IndexError):
                pass

    except requests.exceptions.Timeout:
        yield "AI分析请求超时，请稍后重试"
    except Exception as e:
        yield f"AI分析出错：{str(e)}"


# ==================== Prompt 构建辅助函数 ====================

def _build_task_prompt(task_data):
    """构建任务分析Prompt"""
    prompt = f"""请分析以下AI Agent任务的执行情况，并给出专业建议：

任务名称：{task_data.get('taskName', '')}
任务类型：{task_data.get('taskType', '')}
任务描述：{task_data.get('description', '')}
执行策略：{task_data.get('execStrategy', '')}
优先级：{task_data.get('priority', '')}
当前状态：{task_data.get('status', '')}
总步骤数：{task_data.get('totalSteps', '')}
当前步骤：{task_data.get('currentStep', '')}
执行结果：{task_data.get('result', '暂无')}

请从以下几个方面进行分析：
1. 任务执行效率评估
2. 并发控制策略建议
3. 潜在风险预警
4. 优化改进建议
5. 区块链状态一致性分析"""
    return prompt


TASK_SYSTEM_PROMPT = """你是一个面向AI Agent探测式负载的区块链并发控制系统的专家分析师。
你需要从区块链技术、并发控制、AI Agent任务调度等角度对任务进行全面分析。
请给出专业、具体、可操作的建议。回答使用中文。"""


def _build_blockchain_prompt(nodes_data, blocks_data):
    """构建区块链状态分析Prompt"""
    return f"""请分析以下区块链网络状态：

节点信息：
{json.dumps(nodes_data, ensure_ascii=False, indent=2)}

最新区块信息：
{json.dumps(blocks_data, ensure_ascii=False, indent=2)}

请从以下方面分析：
1. 网络健康状况
2. 节点同步状态
3. 区块生成效率
4. 安全性评估
5. 性能优化建议"""


def _build_concurrency_prompt(monitor_data):
    """构建并发性能分析Prompt"""
    return f"""请分析以下区块链并发控制系统的性能指标：

监控数据：
{json.dumps(monitor_data, ensure_ascii=False, indent=2)}

请从以下方面分析：
1. TPS（每秒交易数）趋势分析
2. 延迟和吞吐量评估
3. 事务冲突率分析
4. 资源使用率评估
5. 并发策略优化建议"""


# ==================== 非流式分析函数（保留兼容） ====================

def analyze_task(task_data):
    """分析AI Agent任务执行情况（非流式）"""
    return ai_analyze(_build_task_prompt(task_data), TASK_SYSTEM_PROMPT)


def analyze_blockchain_status(nodes_data, blocks_data):
    """分析区块链网络状态（非流式）"""
    return ai_analyze(_build_blockchain_prompt(nodes_data, blocks_data))


def analyze_concurrency_performance(monitor_data):
    """分析并发性能指标（非流式）"""
    return ai_analyze(_build_concurrency_prompt(monitor_data))


# ==================== 流式分析函数 ====================

def analyze_task_stream(task_data):
    """分析AI Agent任务执行情况（流式）— 逐步yield文本片段"""
    yield from ai_analyze_stream(_build_task_prompt(task_data), TASK_SYSTEM_PROMPT)


def analyze_blockchain_status_stream(nodes_data, blocks_data):
    """分析区块链网络状态（流式）— 逐步yield文本片段"""
    yield from ai_analyze_stream(_build_blockchain_prompt(nodes_data, blocks_data))


def analyze_concurrency_performance_stream(monitor_data):
    """分析并发性能指标（流式）— 逐步yield文本片段"""
    yield from ai_analyze_stream(_build_concurrency_prompt(monitor_data))
