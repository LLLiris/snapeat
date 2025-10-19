"""
PDF生成服务 - 将健康方案生成美观的PDF报告
"""
import os
import io
from datetime import datetime
from typing import Dict, Any, List
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor, black, white
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.platypus.frames import Frame
from reportlab.platypus.doctemplate import PageTemplate, BaseDocTemplate
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

class HealthReportPDFGenerator:
    """健康报告PDF生成器"""
    
    def __init__(self):
        self.page_width, self.page_height = A4
        self.margin = 0.75 * inch
        self.styles = getSampleStyleSheet()
        self._register_fonts()
        self._setup_styles()
    
    def _register_fonts(self):
        """注册中文字体支持"""
        try:
            # 尝试注册系统中文字体
            import platform
            system = platform.system()
            
            if system == "Windows":
                # Windows系统字体路径
                font_paths = [
                    "C:/Windows/Fonts/simsun.ttc",  # 宋体
                    "C:/Windows/Fonts/simhei.ttf",  # 黑体
                    "C:/Windows/Fonts/msyh.ttc",    # 微软雅黑
                ]
            elif system == "Darwin":  # macOS
                font_paths = [
                    "/System/Library/Fonts/PingFang.ttc",
                    "/Library/Fonts/Arial Unicode MS.ttf",
                ]
            else:  # Linux
                font_paths = [
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
                ]
            
            # 尝试注册第一个可用的字体
            for font_path in font_paths:
                if os.path.exists(font_path):
                    try:
                        pdfmetrics.registerFont(TTFont('ChineseFont', font_path))
                        self.chinese_font = 'ChineseFont'
                        break
                    except:
                        continue
            else:
                # 如果没有找到中文字体，使用默认字体
                self.chinese_font = 'Helvetica'
                
        except Exception as e:
            print(f"注册中文字体失败: {e}")
            self.chinese_font = 'Helvetica'
    
    def _setup_styles(self):
        """设置PDF样式"""
        # 标题样式
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Title'],
            fontSize=24,
            spaceAfter=30,
            textColor=HexColor('#2E86AB'),
            alignment=TA_CENTER,
            fontName=self.chinese_font
        ))
        
        # 副标题样式
        self.styles.add(ParagraphStyle(
            name='CustomHeading1',
            parent=self.styles['Heading1'],
            fontSize=16,
            spaceAfter=12,
            spaceBefore=20,
            textColor=HexColor('#A23B72'),
            fontName=self.chinese_font
        ))
        
        # 小标题样式
        self.styles.add(ParagraphStyle(
            name='CustomHeading2',
            parent=self.styles['Heading2'],
            fontSize=14,
            spaceAfter=8,
            spaceBefore=12,
            textColor=HexColor('#F18F01'),
            fontName=self.chinese_font
        ))
        
        # 正文样式
        self.styles.add(ParagraphStyle(
            name='CustomBody',
            parent=self.styles['Normal'],
            fontSize=11,
            spaceAfter=6,
            leading=14,
            alignment=TA_JUSTIFY,
            fontName=self.chinese_font
        ))
        
        # 列表样式
        self.styles.add(ParagraphStyle(
            name='CustomBullet',
            parent=self.styles['Normal'],
            fontSize=10,
            spaceAfter=4,
            leftIndent=20,
            bulletIndent=10,
            fontName=self.chinese_font
        ))
    
    def generate_health_report(self, plan_data: Dict[str, Any], analysis_data: Dict[str, Any] = None) -> bytes:
        """
        生成健康报告PDF
        
        Args:
            plan_data: 个性化方案数据
            analysis_data: 营养分析数据（可选）
        
        Returns:
            PDF文件的字节数据
        """
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=self.margin,
            leftMargin=self.margin,
            topMargin=self.margin,
            bottomMargin=self.margin
        )
        
        # 构建PDF内容
        story = []
        
        # 添加标题页
        self._add_title_page(story, plan_data)
        
        # 添加营养分析（如果有）
        if analysis_data:
            self._add_nutrition_analysis(story, analysis_data)
        
        # 添加健康分析
        self._add_health_analysis(story, plan_data)
        
        # 添加膳食建议
        self._add_diet_recommendations(story, plan_data)
        
        # 添加运动方案
        self._add_fitness_plan(story, plan_data)
        
        # 添加页脚信息
        self._add_footer_info(story, plan_data)
        
        # 生成PDF
        doc.build(story)
        buffer.seek(0)
        return buffer.getvalue()
    
    def _add_title_page(self, story: List, plan_data: Dict[str, Any]):
        """添加标题页"""
        # 主标题
        title = Paragraph("🥗 个性化健康方案报告", self.styles['CustomTitle'])
        story.append(title)
        story.append(Spacer(1, 20))
        
        # 基本信息表格
        basic_info = [
            ['生成时间', plan_data.get('created_at', datetime.now().strftime('%Y年%m月%d日 %H:%M'))],
            ['健康目标', plan_data.get('health_goal', '保持健康')],
            ['饮食需求', ', '.join(plan_data.get('dietary_needs', []))],
            ['方案ID', f"#{plan_data.get('plan_id', 'N/A')}"]
        ]
        
        table = Table(basic_info, colWidths=[2*inch, 4*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), HexColor('#F0F8FF')),
            ('TEXTCOLOR', (0, 0), (-1, -1), black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), self.chinese_font),
            ('FONTNAME', (1, 0), (1, -1), self.chinese_font),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('GRID', (0, 0), (-1, -1), 1, HexColor('#CCCCCC')),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('ROWBACKGROUNDS', (0, 0), (-1, -1), [HexColor('#F9F9F9'), white])
        ]))
        
        story.append(table)
        story.append(Spacer(1, 30))
        
        # 说明文字
        intro_text = """
        本报告基于AI智能分析生成，为您提供个性化的营养建议、膳食规划和运动方案。
        请结合自身实际情况，在专业人士指导下合理使用本方案。
        """
        intro = Paragraph(intro_text, self.styles['CustomBody'])
        story.append(intro)
        story.append(PageBreak())
    
    def _add_nutrition_analysis(self, story: List, analysis_data: Dict[str, Any]):
        """添加营养分析部分"""
        story.append(Paragraph("📊 营养成分分析", self.styles['CustomHeading1']))
        
        if 'total_nutrition' in analysis_data:
            nutrition = analysis_data['total_nutrition']
            
            # 营养成分表格
            nutrition_data = [
                ['营养成分', '含量', '单位'],
                ['热量', f"{nutrition.get('calories_100g', 0):.1f}", 'kcal'],
                ['蛋白质', f"{nutrition.get('protein_100g', 0):.1f}", 'g'],
                ['脂肪', f"{nutrition.get('fat_100g', 0):.1f}", 'g'],
                ['碳水化合物', f"{nutrition.get('carbs_100g', 0):.1f}", 'g']
            ]
            
            table = Table(nutrition_data, colWidths=[2*inch, 1.5*inch, 1*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), HexColor('#2E86AB')),
                ('TEXTCOLOR', (0, 0), (-1, 0), white),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), self.chinese_font),
                ('FONTNAME', (0, 1), (-1, -1), self.chinese_font),
                ('FONTSIZE', (0, 0), (-1, -1), 11),
                ('GRID', (0, 0), (-1, -1), 1, HexColor('#CCCCCC')),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [HexColor('#F0F8FF'), white])
            ]))
            
            story.append(table)
            story.append(Spacer(1, 20))
        
        # 识别的食物
        if 'identified_foods' in analysis_data and analysis_data['identified_foods']:
            story.append(Paragraph("🍎 识别的食物", self.styles['CustomHeading2']))
            foods_text = "、".join(analysis_data['identified_foods'])
            story.append(Paragraph(foods_text, self.styles['CustomBody']))
            story.append(Spacer(1, 15))
    
    def _add_health_analysis(self, story: List, plan_data: Dict[str, Any]):
        """添加健康分析部分"""
        story.append(Paragraph("🎯 健康分析与建议", self.styles['CustomHeading1']))
        
        health_analysis = plan_data.get('health_analysis', '')
        if health_analysis:
            # 将文本按段落分割
            paragraphs = health_analysis.split('\n\n')
            for para in paragraphs:
                if para.strip():
                    # 检查是否是标题（包含##或emoji）
                    if para.strip().startswith('##') or any(emoji in para for emoji in ['🎯', '💡', '⚠️', '📋']):
                        # 移除##标记
                        title_text = para.replace('##', '').strip()
                        story.append(Paragraph(title_text, self.styles['CustomHeading2']))
                    else:
                        story.append(Paragraph(para.strip(), self.styles['CustomBody']))
                    story.append(Spacer(1, 8))
        
        story.append(Spacer(1, 15))
    
    def _add_diet_recommendations(self, story: List, plan_data: Dict[str, Any]):
        """添加膳食建议部分"""
        story.append(Paragraph("🍽️ 膳食建议", self.styles['CustomHeading1']))
        
        diet_recommendations = plan_data.get('diet_recommendations', [])
        if diet_recommendations:
            for i, recommendation in enumerate(diet_recommendations, 1):
                bullet_text = f"• {recommendation}"
                story.append(Paragraph(bullet_text, self.styles['CustomBullet']))
        else:
            story.append(Paragraph("暂无具体膳食建议", self.styles['CustomBody']))
        
        story.append(Spacer(1, 20))
    
    def _add_fitness_plan(self, story: List, plan_data: Dict[str, Any]):
        """添加运动方案部分"""
        story.append(Paragraph("🏋️ 运动方案", self.styles['CustomHeading1']))
        
        fitness_plan = plan_data.get('fitness_plan', '')
        if fitness_plan:
            # 将运动方案按段落分割
            paragraphs = fitness_plan.split('\n\n')
            for para in paragraphs:
                if para.strip():
                    # 检查是否是标题
                    if para.strip().startswith('**') or any(keyword in para for keyword in ['运动类型', '每周运动', '注意事项']):
                        # 处理粗体标记
                        title_text = para.replace('**', '').strip()
                        story.append(Paragraph(title_text, self.styles['CustomHeading2']))
                    else:
                        story.append(Paragraph(para.strip(), self.styles['CustomBody']))
                    story.append(Spacer(1, 8))
        else:
            story.append(Paragraph("暂无具体运动方案", self.styles['CustomBody']))
        
        story.append(Spacer(1, 20))
    
    def _add_footer_info(self, story: List, plan_data: Dict[str, Any]):
        """添加页脚信息"""
        story.append(Spacer(1, 30))
        
        footer_text = """
        <b>免责声明：</b><br/>
        本报告由AI系统自动生成，仅供参考。具体的饮食和运动计划应根据个人身体状况、
        健康状态和医生建议进行调整。如有特殊健康问题，请咨询专业医师。
        <br/><br/>
        <i>生成时间：{}</i><br/>
        <i>技术支持：膳知(NutriMind) AI营养分析系统</i>
        """.format(datetime.now().strftime('%Y年%m月%d日 %H:%M'))
        
        footer = Paragraph(footer_text, self.styles['CustomBody'])
        story.append(footer)


def generate_health_plan_pdf(plan_data: Dict[str, Any], analysis_data: Dict[str, Any] = None) -> bytes:
    """
    生成健康方案PDF的便捷函数
    
    Args:
        plan_data: 个性化方案数据
        analysis_data: 营养分析数据（可选）
    
    Returns:
        PDF文件的字节数据
    """
    generator = HealthReportPDFGenerator()
    return generator.generate_health_report(plan_data, analysis_data)