#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
工作流处理器 - 自动处理工作内容并更新日报
功能：
1. 接收用户输入的工作内容
2. 自动总结简化
3. 智能识别并选择事项类型
4. 自动更新日报文件
"""

import re
import json
from datetime import datetime
import os

class WorkFlowProcessor:
    def __init__(self, daily_report_path):
        self.daily_report_path = daily_report_path
        self.categories = [
            "部门会议",
            "客户技术/产品交流会/供应商交流会", 
            "市场/技术洞察分析",
            "技术管理工作",
            "专利管理工作",
            "预算预测/数据统计/报表分析/战略解码",
            "费用管控/工时管控/会议安排/资产管理",
            "流程建设梳理/系统维护开发等",
            "内外审核",
            "IPD GPO组织工作",
            "产品事业部事务",
            "其他协调工作",
            "体系负责人",
            "团队管理",
            "培训",
            "请假",
            "自我学习"
        ]
        
        # 关键词映射表
        self.keyword_mapping = {
            "部门会议": ["部门", "例会", "周会", "月会", "会议"],
            "客户技术/产品交流会/供应商交流会": ["客户", "供应商", "交流", "产品", "技术交流"],
            "市场/技术洞察分析": ["市场", "洞察", "分析", "调研", "趋势"],
            "技术管理工作": ["技术", "管理", "开发", "架构", "系统"],
            "专利管理工作": ["专利", "知识产权", "IP"],
            "预算预测/数据统计/报表分析/战略解码": ["预算", "数据", "报表", "统计", "预测", "战略"],
            "费用管控/工时管控/会议安排/资产管理": ["费用", "工时", "资产", "管控", "安排"],
            "流程建设梳理/系统维护开发等": ["流程", "系统", "维护", "建设", "梳理"],
            "内外审核": ["审核", "内审", "外审", "检查"],
            "IPD GPO组织工作": ["IPD", "GPO", "组织"],
            "产品事业部事务": ["产品", "事业部", "项目"],
            "其他协调工作": ["协调", "沟通", "支持"],
            "体系负责人": ["体系", "负责人", "管理"],
            "团队管理": ["团队", "管理", "领导"],
            "培训": ["培训", "学习", "教育"],
            "请假": ["请假", "休假", "缺勤"],
            "自我学习": ["学习", "自学", "提升"]
        }
    
    def summarize_content(self, content):
        """总结简化工作内容 - 去除口语化日期词汇"""
        # 如果内容过短，直接返回原内容
        if len(content.strip()) <= 10:
            return content.strip()
        
        # 去除口语化日期词汇
        date_words = ['今天', '今日', '明天', '明日', '后天', '大后天', '昨天', '昨日', '前天', 
                     '上午', '下午', '晚上', '早上', '中午', '傍晚', '深夜']
        
        # 构建正则表达式模式
        date_pattern = r'(' + '|'.join(date_words) + r')'
        
        # 移除日期词汇和冗余词语
        simplified = re.sub(date_pattern, '', content)
        simplified = re.sub(r'的|了|在|和|与|及|等|将|要|准备|计划', '', simplified)
        
        # 清理多余的空格和标点
        simplified = re.sub(r'\s+', ' ', simplified).strip()
        simplified = re.sub(r'^[，。！？；]', '', simplified)
        
        # 提取关键信息
        sentences = re.split(r'[。！？；]', simplified)
        key_sentences = [s.strip() for s in sentences if len(s.strip()) > 3]
        
        # 如果没有提取到关键句子，返回清理后的原内容
        if not key_sentences:
            # 进一步简化，只保留核心动词和名词
            words = simplified.split()
            if len(words) > 5:
                return ' '.join(words[:5]) + '...'
            return simplified
        
        # 限制长度，确保简洁
        if len(key_sentences) > 2:
            key_sentences = key_sentences[:2]
        
        result = '。'.join(key_sentences)
        # 确保结果不以句号开头或结尾异常
        if result and not result.endswith('。'):
            result += '。'
        
        # 最终清理
        result = re.sub(r'^[，。！？；\s]+', '', result)
        result = re.sub(r'[，。！？；\s]+$', '', result)
        
        return result
    
    def categorize_work(self, content):
        """智能识别事项类型"""
        matched_categories = []
        
        for category, keywords in self.keyword_mapping.items():
            for keyword in keywords:
                if keyword in content:
                    matched_categories.append(category)
                    break
        
        # 去重并排序
        matched_categories = list(set(matched_categories))
        
        # 如果没有匹配到，默认选择"其他协调工作"
        if not matched_categories:
            matched_categories = ["其他协调工作"]
        
        return matched_categories
    
    def extract_date_from_content(self, content):
        """从工作内容中提取日期信息"""
        import datetime
        
        # 日期关键词映射
        date_keywords = {
            '今天': datetime.datetime.now(),
            '今日': datetime.datetime.now(),
            '明天': datetime.datetime.now() + datetime.timedelta(days=1),
            '明日': datetime.datetime.now() + datetime.timedelta(days=1),
            '后天': datetime.datetime.now() + datetime.timedelta(days=2),
            '大后天': datetime.datetime.now() + datetime.timedelta(days=3),
            '昨天': datetime.datetime.now() - datetime.timedelta(days=1),
            '昨日': datetime.datetime.now() - datetime.timedelta(days=1),
            '前天': datetime.datetime.now() - datetime.timedelta(days=2),
        }
        
        # 检查是否包含日期关键词
        for keyword, date_obj in date_keywords.items():
            if keyword in content:
                return date_obj.strftime("%Y-%m-%d")
        
        # 检查是否包含具体日期格式（如4.30、4月30日等）
        date_patterns = [
            (r'(\d{1,2})\.(\d{1,2})', '2026'),  # 4.30格式
            (r'(\d{1,2})月(\d{1,2})日?', '2026'),  # 4月30日格式
            (r'(\d{4})-(\d{1,2})-(\d{1,2})', ''),  # 2026-04-30格式
        ]
        
        for pattern, year_prefix in date_patterns:
            match = re.search(pattern, content)
            if match:
                if year_prefix:
                    # 对于没有年份的日期，添加当前年份
                    month, day = match.groups()
                    return f"{year_prefix}-{month.zfill(2)}-{day.zfill(2)}"
                else:
                    # 已经有完整年份的日期
                    return match.group()
        
        # 默认使用当前日期
        return datetime.datetime.now().strftime("%Y-%m-%d")
    
    def update_daily_report(self, categories, summarized_content, raw_content):
        """更新日报文件 - 根据内容中的日期信息添加到对应日期"""
        try:
            # 读取现有文件
            with open(self.daily_report_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 从工作内容中提取日期
            target_date = self.extract_date_from_content(raw_content)
            current_time = datetime.now().strftime("%H:%M")
            
            # 构建新的工作记录条目
            categories_text = '、'.join(categories)
            new_work_entry = f'- **{current_time}** - {categories_text} - {summarized_content}\n'
            
            # 检查是否已有该日期的汇总
            date_pattern = f'### {target_date}'
            if date_pattern in content:
                # 已有该日期汇总，插入到该日期的工作记录中
                date_start = content.find(date_pattern)
                # 找到下一个日期或分隔符
                next_section_start = content.find('\n### ', date_start + 1)
                if next_section_start == -1:
                    next_section_start = content.find('\n---', date_start + 1)
                
                if next_section_start != -1:
                    # 找到该日期汇总中的工作记录列表开始位置
                    work_list_start = content.find('\n- ', date_start)
                    if work_list_start != -1:
                        # 插入到工作记录列表的开头
                        content = content[:work_list_start] + '\n' + new_work_entry + content[work_list_start:]
                    else:
                        # 直接插入到日期标题后
                        content = content[:date_start + len(date_pattern)] + '\n' + new_work_entry + content[date_start + len(date_pattern):]
            else:
                # 创建新的日期汇总
                new_date_section = f'''\n### {target_date}
{new_work_entry}
'''
                
                # 插入到工作记录汇总区域的开始位置
                summary_start = content.find('## 工作记录汇总') + len('## 工作记录汇总')
                if summary_start != -1:
                    # 找到第一个日期汇总或分隔符
                    first_date_pos = content.find('\n### ', summary_start)
                    if first_date_pos != -1:
                        content = content[:first_date_pos] + new_date_section + content[first_date_pos:]
                    else:
                        # 直接插入到汇总区域末尾
                        content = content.replace('## 工作记录汇总\n', f'## 工作记录汇总{new_date_section}')
            
            # 更新处理结果预览区域
            categories_pattern = r'\*\*识别结果\*\*: .+'
            categories_replacement = f'**识别结果**: {", ".join(categories)}'
            content = re.sub(categories_pattern, categories_replacement, content)
            
            desc_pattern = r'\*\*简要工作描述\*\*: .+'
            desc_replacement = f'**简要工作描述**: {summarized_content}'
            content = re.sub(desc_pattern, desc_replacement, content)
            
            # 写入文件
            with open(self.daily_report_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            print(f"📅 工作记录已添加到日期: {target_date}")
            return True
            
        except Exception as e:
            print(f"更新日报文件时出错: {e}")
            return False
    
    def process_work_content(self, raw_content):
        """处理工作内容的主函数 - 识别、简化并自动更新日报"""
        
        print("=== 工作内容处理结果 ===")
        
        # 1. 总结简化
        summarized = self.summarize_content(raw_content)
        print(f"📝 总结简化: {summarized}")
        
        # 2. 事项分类
        categories = self.categorize_work(raw_content)
        print(f"🏷️  识别事项: {', '.join(categories)}")
        
        # 3. 自动更新日报文件
        success = self.update_daily_report(categories, summarized, raw_content)
        
        if success:
            print("✅ 处理完成！日报文件已自动更新。")
            print("\n处理结果已保存到日报文件中：")
            print(f"- 工作类型: {', '.join(categories)}")
            print(f"- 工作描述: {summarized}")
        else:
            print("❌ 日报更新失败，请手动复制以下结果：")
            result_text = f"""
**自动识别的工作类型**: {', '.join(categories)}
**简要工作描述**: {summarized}
"""
            print(result_text)
        
        return {
            'summarized_content': summarized,
            'categories': categories,
            'update_success': success
        }

def main():
    """主函数 - 交互式处理"""
    # 设置编码
    import sys
    import codecs
    sys.stdout = codecs.getwriter("utf-8")(sys.stdout.buffer)
    
    processor = WorkFlowProcessor("d:\\Gemini_Projects\\work_report_tool\\日报.md")
    
    print("=== 工作内容识别器 ===")
    print("请输入您的工作内容（输入'退出'结束）:")
    print("系统将自动识别工作类型并生成简要描述")
    
    while True:
        print("\n" + "="*50)
        work_content = input("工作内容: ").strip()
        
        if work_content.lower() in ['退出', 'exit', 'quit']:
            print("感谢使用工作内容识别器！")
            break
        
        if not work_content:
            print("请输入有效的工作内容")
            continue
        
        # 处理工作内容
        result = processor.process_work_content(work_content)
        
        print(f"\n处理完成！日报文件已自动更新。")

if __name__ == "__main__":
    main()