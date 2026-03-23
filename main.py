# -*- coding: utf-8 -*-
"""
股票排行榜查询工具

获取 A 股涨幅榜、跌幅榜、5分钟涨速排行榜数据（数据来源：东方财富）

用法:
    python main.py up       # 涨幅榜
    python main.py down     # 跌幅榜
    python main.py speed    # 5分钟涨速榜
    python main.py all      # 全部榜单
    python main.py          # 默认涨幅榜
"""

import requests
import sys

# 确保输出编码正确
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')


def get_stock_rank(rank_type='up', count=20):
    """
    获取股票排行榜

    Args:
        rank_type: 'up' 涨幅榜, 'down' 跌幅榜, 'speed' 5分钟涨速榜
        count: 返回条数

    Returns:
        list: 股票数据列表
    """
    base_url = "https://push2.eastmoney.com/api/qt/clist/get"
    fields = "f12,f14,f2,f3,f4,f5,f6"

    params = {
        'fs': 'm:0+t:6,m:0+t:80,m:1+t:2,m:1+t:23',  # A股
        'fields': fields,
        'pn': 1,
        'pz': count,
    }

    if rank_type == 'up':
        params['fid'] = 'f3'
        params['po'] = 1
    elif rank_type == 'down':
        params['fid'] = 'f3'
        params['po'] = 0
    elif rank_type == 'speed':
        params['fid'] = 'f169'
        params['po'] = 1
        params['fields'] = fields + ',f169'
    else:
        params['fid'] = 'f3'
        params['po'] = 1

    headers = {'User-Agent': 'Mozilla/5.0'}

    try:
        resp = requests.get(base_url, params=params, headers=headers, timeout=10)
        data = resp.json()

        if data.get('data') and data['data'].get('diff'):
            diff = data['data']['diff']
            items = [diff[k] for k in sorted(diff.keys(), key=lambda x: int(x))]
            return items
    except Exception as e:
        print(f"获取数据失败: {e}", file=sys.stderr)
    return []


def format_table(items, title="股票排行榜", show_speed=False):
    """
    格式化为 Markdown 表格

    Args:
        items: 股票数据列表
        title: 表格标题
        show_speed: 是否显示5分钟涨速

    Returns:
        str: Markdown 格式的表格
    """
    if not items:
        return f"### {title}\n\n暂无数据"

    lines = [f"### {title}\n"]

    if show_speed:
        lines.append('| 序号 | 代码 | 名称 | 最新价 | 涨跌幅 | 5分钟涨速 | 成交量(手) | 成交额(万) |')
        lines.append('|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|')
        for i, s in enumerate(items, 1):
            code = s.get('f12', '')
            name = s.get('f14', '')
            price = s.get('f2', 0) / 100 if s.get('f2', 0) > 0 else 0
            pct = s.get('f3', 0) / 100
            speed = s.get('f169', 0) / 100
            vol = s.get('f5', 0)
            amount = round(s.get('f6', 0) / 10000, 2)
            lines.append(f'| {i} | {code} | {name} | {price:.2f} | {pct:+.2f}% | {speed:+.2f}% | {vol} | {amount} |')
    else:
        lines.append('| 序号 | 代码 | 名称 | 最新价 | 涨跌幅 | 涨跌额 | 成交量(手) | 成交额(万) |')
        lines.append('|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|')
        for i, s in enumerate(items, 1):
            code = s.get('f12', '')
            name = s.get('f14', '')
            price = s.get('f2', 0) / 100 if s.get('f2', 0) > 0 else 0
            pct = s.get('f3', 0) / 100
            amt = s.get('f4', 0) / 100
            vol = s.get('f5', 0)
            amount = round(s.get('f6', 0) / 10000, 2)
            lines.append(f'| {i} | {code} | {name} | {price:.2f} | {pct:+.2f}% | {amt:.2f} | {vol} | {amount} |')

    return '\n'.join(lines)


def get_rank_up(count=20):
    """获取涨幅榜"""
    items = get_stock_rank('up', count)
    return format_table(items, "📈 涨幅榜 TOP " + str(count))


def get_rank_down(count=20):
    """获取跌幅榜"""
    items = get_stock_rank('down', count)
    return format_table(items, "📉 跌幅榜 TOP " + str(count))


def get_rank_speed(count=20):
    """获取5分钟涨速榜"""
    items = get_stock_rank('speed', count)
    return format_table(items, "⏱️ 5分钟涨速榜 TOP " + str(count), show_speed=True)


def get_all_ranks(count=20):
    """获取所有榜单"""
    results = []
    results.append(get_rank_up(count))
    results.append("")
    results.append(get_rank_down(count))
    results.append("")
    results.append(get_rank_speed(count))
    return '\n'.join(results)


def main():
    """主函数 - 命令行入口"""
    if len(sys.argv) < 2:
        rank_type = 'up'
    else:
        rank_type = sys.argv[1].lower()

    count = 20
    if len(sys.argv) >= 3:
        try:
            count = int(sys.argv[2])
        except ValueError:
            pass

    if rank_type == 'up':
        print(get_rank_up(count))
    elif rank_type == 'down':
        print(get_rank_down(count))
    elif rank_type == 'speed':
        print(get_rank_speed(count))
    elif rank_type == 'all':
        print(get_all_ranks(count))
    else:
        print(f"未知类型: {rank_type}")
        print("用法: python main.py [up|down|speed|all] [数量]")
        sys.exit(1)


if __name__ == '__main__':
    main()
