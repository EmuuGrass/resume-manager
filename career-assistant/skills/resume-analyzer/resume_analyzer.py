#!/usr/bin/env python3
"""
简历分析工具 - 基础版本
"""

import re
from datetime import datetime

class ResumeAnalyzer:
    """简历分析器"""
    
    def __init__(self):
        self.keywords = {
            'technical': ['Python', 'Java', 'JavaScript', 'SQL', 'Linux', 'Docker', 'Kubernetes', 'AWS', 'Git'],
            'management': ['领导', '管理', '团队', '项目', '战略', '规划', '协调', '组织'],
            'soft_skills': ['沟通', '协作', '解决问题', '创新', '学习能力', '责任心', '主动性']
        }
        
    def analyze_text(self, text):
        """分析简历文本"""
        analysis = {
            'score': 0,
            'strengths': [],
            'improvements': [],
            'keyword_matches': {},
            'suggestions': []
        }
        
        # 基础检查
        analysis['score'] = self._calculate_basic_score(text)
        
        # 关键词匹配
        analysis['keyword_matches'] = self._match_keywords(text)
        
        # 识别优势
        analysis['strengths'] = self._identify_strengths(text, analysis['keyword_matches'])
        
        # 改进建议
        analysis['improvements'] = self._suggest_improvements(text, analysis['keyword_matches'])
        
        # 具体建议
        analysis['suggestions'] = self._generate_suggestions(text)
        
        return analysis
    
    def _calculate_basic_score(self, text):
        """计算基础分数"""
        score = 5  # 基础分
        
        # 检查长度
        if len(text) > 500:
            score += 1
        
        # 检查量化词汇
        quantifiers = ['实现', '提升', '降低', '增加', '减少', '优化', '改进']
        quantifier_count = sum(1 for q in quantifiers if q in text)
        if quantifier_count >= 3:
            score += 1
        
        # 检查具体数字
        number_pattern = r'\d+%|\d+\.\d+|\d+'
        numbers = re.findall(number_pattern, text)
        if len(numbers) >= 3:
            score += 1
        
        # 检查技能列表
        skill_pattern = r'[A-Za-z]+[+\s]*[A-Za-z]*'
        skills = re.findall(skill_pattern, text)
        if len(skills) >= 5:
            score += 1
        
        return min(score, 10)  # 最高10分
    
    def _match_keywords(self, text):
        """匹配关键词"""
        matches = {}
        
        for category, words in self.keywords.items():
            category_matches = []
            for word in words:
                if word in text:
                    category_matches.append(word)
            
            if category_matches:
                matches[category] = {
                    'count': len(category_matches),
                    'words': category_matches
                }
        
        return matches
    
    def _identify_strengths(self, text, keyword_matches):
        """识别优势"""
        strengths = []
        
        # 技术技能优势
        if 'technical' in keyword_matches and keyword_matches['technical']['count'] >= 3:
            strengths.append(f"技术技能突出：掌握{keyword_matches['technical']['count']}项关键技术")
        
        # 管理能力优势
        if 'management' in keyword_matches and keyword_matches['management']['count'] >= 2:
            strengths.append("管理经验丰富")
        
        # 软技能优势
        if 'soft_skills' in keyword_matches and keyword_matches['soft_skills']['count'] >= 3:
            strengths.append("软技能全面")
        
        # 量化成果
        if '实现' in text or '提升' in text or '降低' in text:
            strengths.append("注重成果量化")
        
        return strengths
    
    def _suggest_improvements(self, text, keyword_matches):
        """提出改进建议"""
        improvements = []
        
        # 检查技术关键词
        if 'technical' not in keyword_matches or keyword_matches['technical']['count'] < 2:
            improvements.append("增加技术技能描述，特别是与目标职位相关的技能")
        
        # 检查量化描述
        number_pattern = r'\d+%|\d+\.\d+|\d+'
        numbers = re.findall(number_pattern, text)
        if len(numbers) < 2:
            improvements.append("增加量化成果描述，使用具体数字展示贡献")
        
        # 检查成就动词
        action_verbs = ['领导', '实现', '创建', '改进', '优化', '提升', '降低']
        verb_count = sum(1 for verb in action_verbs if verb in text)
        if verb_count < 3:
            improvements.append("使用更多行动动词描述成就，如'领导'、'实现'、'创建'等")
        
        # 检查技能分类
        if '技能' not in text or '能力' not in text:
            improvements.append("明确列出技能分类，便于HR快速识别")
        
        return improvements
    
    def _generate_suggestions(self, text):
        """生成具体建议"""
        suggestions = []
        
        # 格式建议
        suggestions.append("1. 确保简历为PDF格式，避免格式错乱")
        suggestions.append("2. 控制在一页或两页内，突出重点")
        suggestions.append("3. 使用清晰的章节标题：教育背景、工作经历、项目经验、技能等")
        
        # 内容建议
        suggestions.append("4. 每个工作经历使用'行动-结果'格式描述")
        suggestions.append("5. 量化成果，如'提升效率30%'、'降低成本20%'")
        suggestions.append("6. 根据目标职位调整关键词")
        
        # ATS优化建议
        suggestions.append("7. 避免使用表格、图片、特殊符号")
        suggestions.append("8. 使用标准字体（如Arial, Times New Roman）")
        suggestions.append("9. 确保联系方式清晰可见")
        
        return suggestions
    
    def generate_report(self, analysis):
        """生成分析报告"""
        report = []
        report.append("📄 简历分析报告")
        report.append("=" * 50)
        report.append(f"📅 分析时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        report.append("")
        
        # 总体评分
        report.append(f"🎯 总体评分: {analysis['score']}/10")
        report.append("")
        
        # 优势
        if analysis['strengths']:
            report.append("✅ 主要优势:")
            for strength in analysis['strengths']:
                report.append(f"   • {strength}")
            report.append("")
        
        # 关键词匹配
        if analysis['keyword_matches']:
            report.append("🔑 关键词匹配情况:")
            for category, match_info in analysis['keyword_matches'].items():
                category_name = {
                    'technical': '技术技能',
                    'management': '管理能力', 
                    'soft_skills': '软技能'
                }.get(category, category)
                
                words = ', '.join(match_info['words'])
                report.append(f"   • {category_name}: {match_info['count']}个 ({words})")
            report.append("")
        
        # 改进建议
        if analysis['improvements']:
            report.append("📝 改进建议:")
            for improvement in analysis['improvements']:
                report.append(f"   • {improvement}")
            report.append("")
        
        # 具体建议
        if analysis['suggestions']:
            report.append("💡 具体优化建议:")
            for suggestion in analysis['suggestions']:
                report.append(f"   {suggestion}")
        
        return "\n".join(report)

def main():
    """主函数"""
    print("📄 简历分析工具")
    print("=" * 50)
    
    # 示例简历文本
    sample_resume = """
    张三
    软件工程师 | 3年经验
    电话: 13800138000 | 邮箱: zhangsan@example.com
    
    工作经历:
    - ABC科技有限公司 (2022-至今)
      软件工程师
      • 使用Python开发后端API，提升系统性能30%
      • 领导3人团队完成微服务架构迁移
      • 实现自动化测试，减少bug率40%
    
    - XYZ软件公司 (2020-2022)
      初级开发工程师
      • 参与Java Web项目开发
      • 协助团队完成数据库优化
      • 学习并应用Docker容器化技术
    
    技能:
    • 编程语言: Python, Java, JavaScript
    • 框架: Spring Boot, Django, React
    • 工具: Git, Docker, AWS, Linux
    • 软技能: 团队协作，问题解决，沟通能力
    
    教育背景:
    • 计算机科学学士，某大学，2016-2020
    """
    
    analyzer = ResumeAnalyzer()
    analysis = analyzer.analyze_text(sample_resume)
    report = analyzer.generate_report(analysis)
    
    print(report)
    print("=" * 50)
    print("💡 提示: 这是一个基础分析，实际简历请上传文件进行详细分析")

if __name__ == "__main__":
    main()