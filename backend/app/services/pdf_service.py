"""
现代化健康报告PDF生成服务
基于专业设计方案，提供清晰的视觉层级和品牌一致性
"""

import os
import io
from datetime import datetime
from typing import Dict, Any, List
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.lib.colors import HexColor, black, white
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
from reportlab.platypus.doctemplate import PageTemplate, BaseDocTemplate
from reportlab.platypus.frames import Frame
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY, TA_RIGHT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.graphics.shapes import Drawing, Line, Rect
from reportlab.platypus.flowables import Flowable


class HeaderFooterCanvas:
    """自定义页眉页脚画布"""
    
    def __init__(self, plan_data: Dict[str, Any]):
        self.plan_data = plan_data
        self.brand_blue = HexColor('#1E3A8A')  # 科技蓝
        self.light_gray = HexColor('#9CA3AF')  # 浅灰色
        self.separator_gray = HexColor('#E5E7EB')  # 分隔线灰色
    
    def draw_header(self, canvas, doc):
        """绘制页眉"""
        canvas.saveState()
        
        # 页眉高度和位置
        header_y = A4[1] - 1.5*cm
        
        # 左侧Logo和品牌名
        canvas.setFont('ChineseFont', 14)
        canvas.setFillColor(self.brand_blue)
        canvas.drawString(2*cm, header_y, "膳知 (NutriMind)")
        
        # 右侧日期
        canvas.setFont('ChineseFont', 10)
        canvas.setFillColor(self.light_gray)
        date_str = datetime.now().strftime('%Y年%m月%d日')
        date_width = canvas.stringWidth(date_str, 'ChineseFont', 10)
        canvas.drawString(A4[0] - 2*cm - date_width, header_y, date_str)
        
        # 分隔线
        canvas.setStrokeColor(self.separator_gray)
        canvas.setLineWidth(0.5)
        canvas.line(2*cm, header_y - 0.5*cm, A4[0] - 2*cm, header_y - 0.5*cm)
        
        canvas.restoreState()
    
    def draw_footer(self, canvas, doc):
        """绘制页脚"""
        canvas.saveState()
        
        # 页脚位置
        footer_y = 1.5*cm
        
        # 分隔线
        canvas.setStrokeColor(self.separator_gray)
        canvas.setLineWidth(0.5)
        canvas.line(2*cm, footer_y + 0.5*cm, A4[0] - 2*cm, footer_y + 0.5*cm)
        
        # 页码（居中）
        canvas.setFont('ChineseFont', 10)
        canvas.setFillColor(self.light_gray)
        page_num = f"- {doc.page} -"
        page_width = canvas.stringWidth(page_num, 'ChineseFont', 10)
        canvas.drawString((A4[0] - page_width) / 2, footer_y, page_num)
        
        # 右侧信息
        canvas.setFont('ChineseFont', 8)
        footer_text = f"膳知(NutriMind) AI营养分析系统"
        text_width = canvas.stringWidth(footer_text, 'ChineseFont', 8)
        canvas.drawString(A4[0] - 2*cm - text_width, footer_y, footer_text)
        
        canvas.restoreState()
    
    def _format_datetime(self) -> str:
        """格式化时间"""
        created_at = self.plan_data.get('created_at', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        if isinstance(created_at, str):
            try:
                dt = datetime.strptime(created_at, '%Y-%m-%d %H:%M:%S')
                return dt.strftime('%Y年%m月%d日 %H:%M')
            except ValueError:
                return datetime.now().strftime('%Y年%m月%d日 %H:%M')
        else:
            return datetime.now().strftime('%Y年%m月%d日 %H:%M')


class CardContainer(Flowable):
    """卡片式内容容器"""
    
    def __init__(self, content, width, height=None):
        Flowable.__init__(self)
        self.content = content
        self.width = width
        self.height = height or 100
        self.card_color = white
        self.border_color = HexColor('#E5E7EB')
        self.shadow_color = HexColor('#F3F4F6')
    
    def draw(self):
        """绘制卡片"""
        canvas = self.canv
        
        # 绘制阴影
        canvas.setFillColor(self.shadow_color)
        canvas.rect(2, -2, self.width, self.height, fill=1, stroke=0)
        
        # 绘制卡片背景
        canvas.setFillColor(self.card_color)
        canvas.setStrokeColor(self.border_color)
        canvas.setLineWidth(0.5)
        canvas.roundRect(0, 0, self.width, self.height, 4, fill=1, stroke=1)


class ModernHealthReportPDFGenerator:
    """现代化健康报告PDF生成器"""
    
    def __init__(self):
        self.page_width, self.page_height = A4
        # 设置较大的页边距：上下2cm，左右1.5cm
        self.left_margin = 1.5 * cm
        self.right_margin = 1.5 * cm
        self.top_margin = 2 * cm
        self.bottom_margin = 2 * cm
        
        # 品牌色彩
        self.brand_blue = HexColor('#1E3A8A')  # 科技蓝
        self.light_gray = HexColor('#6B7280')  # 灰色文字
        self.dark_gray = HexColor('#374151')   # 深灰色
        self.bg_gray = HexColor('#F9FAFB')     # 背景灰
        self.card_border = HexColor('#E5E7EB') # 卡片边框
        
        self.styles = getSampleStyleSheet()
        self.chinese_font = self._register_fonts()
        self._setup_styles()
    
    def _register_fonts(self):
        """注册中文字体"""
        try:
            # Windows系统字体路径
            windows_fonts = [
                'C:/Windows/Fonts/msyh.ttc',    # 微软雅黑
                'C:/Windows/Fonts/simsun.ttc',  # 宋体
                'C:/Windows/Fonts/simhei.ttf',  # 黑体
            ]
            
            for font_path in windows_fonts:
                if os.path.exists(font_path):
                    try:
                        font_name = 'ChineseFont'
                        pdfmetrics.registerFont(TTFont(font_name, font_path))
                        print(f"成功注册字体: {font_path}")
                        return font_name
                    except Exception as e:
                        print(f"注册字体失败 {font_path}: {e}")
                        continue
            
            print("未找到可用的中文字体，使用默认字体")
            return 'Helvetica'
            
        except Exception as e:
            print(f"字体注册过程出错: {e}")
            return 'Helvetica'
    
    def _setup_styles(self):
        """设置现代化样式"""
        
        # 主标题样式 - 大号、居中、科技蓝
        self.styles.add(ParagraphStyle(
            name='MainTitle',
            parent=self.styles['Title'],
            fontSize=28,
            spaceAfter=40,
            spaceBefore=20,
            textColor=self.brand_blue,
            alignment=TA_CENTER,
            fontName=self.chinese_font,
            leading=34
        ))
        
        # 大标题样式 - 带左侧装饰线的科技蓝标题
        self.styles.add(ParagraphStyle(
            name='SectionTitle',
            parent=self.styles['Heading1'],
            fontSize=16,
            spaceAfter=8,
            spaceBefore=20,
            textColor=self.brand_blue,
            fontName=self.chinese_font,
            leading=20,
            leftIndent=12,
            borderWidth=0,
            borderPadding=0
        ))
        
        # 信息标签样式 - 灰色、中号
        self.styles.add(ParagraphStyle(
            name='InfoLabel',
            parent=self.styles['Normal'],
            fontSize=12,
            textColor=self.light_gray,
            fontName=self.chinese_font,
            spaceAfter=8,
            leading=16
        ))
        
        # 信息值样式 - 黑色、加粗
        self.styles.add(ParagraphStyle(
            name='InfoValue',
            parent=self.styles['Normal'],
            fontSize=12,
            textColor=black,
            fontName=self.chinese_font,
            spaceAfter=8,
            leading=16
        ))
        
        # 现代化内容样式 - 清晰易读，优化间距
        self.styles.add(ParagraphStyle(
            name='CardContent',
            parent=self.styles['Normal'],
            fontSize=11,
            spaceAfter=12,
            spaceBefore=4,
            leading=20,
            textColor=self.dark_gray,
            fontName=self.chinese_font,
            alignment=TA_LEFT,
            firstLineIndent=0,
            leftIndent=16,
            rightIndent=16
        ))
        
        # 现代化列表项样式 - 优化的项目符号和间距
        self.styles.add(ParagraphStyle(
            name='BulletItem',
            parent=self.styles['Normal'],
            fontSize=11,
            spaceAfter=6,
            spaceBefore=2,
            leftIndent=24,
            bulletIndent=8,
            fontName=self.chinese_font,
            textColor=self.dark_gray,
            leading=20,
            bulletColor=self.brand_blue
        ))
        
        # 标题内容样式 - 用于章节介绍
        self.styles.add(ParagraphStyle(
            name='SectionIntro',
            parent=self.styles['Normal'],
            fontSize=12,
            spaceAfter=14,
            spaceBefore=6,
            leading=20,
            textColor=self.dark_gray,
            fontName=self.chinese_font,
            alignment=TA_LEFT,
            leftIndent=16,
            rightIndent=16
        ))
        
        # 免责声明样式 - 小号、灰色背景
        self.styles.add(ParagraphStyle(
            name='Disclaimer',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=self.light_gray,
            fontName=self.chinese_font,
            leading=14,
            alignment=TA_JUSTIFY,
            spaceAfter=6
        ))
    
    def _format_datetime(self, plan_data: Dict[str, Any]) -> str:
        """格式化时间为中文格式"""
        created_at = plan_data.get('created_at', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        if isinstance(created_at, str):
            try:
                dt = datetime.strptime(created_at, '%Y-%m-%d %H:%M:%S')
                return dt.strftime('%Y年%m月%d日 %H:%M')
            except ValueError:
                return datetime.now().strftime('%Y年%m月%d日 %H:%M')
        else:
            return datetime.now().strftime('%Y年%m月%d日 %H:%M')
    
    def generate_health_report(self, plan_data: Dict[str, Any], analysis_data: Dict[str, Any] = None) -> bytes:
        """生成现代化健康报告PDF"""
        buffer = io.BytesIO()
        
        # 创建自定义文档模板
        doc = BaseDocTemplate(
            buffer,
            pagesize=A4,
            leftMargin=self.left_margin,
            rightMargin=self.right_margin,
            topMargin=self.top_margin + 1*cm,  # 为页眉留空间
            bottomMargin=self.bottom_margin + 1*cm  # 为页脚留空间
        )
        
        # 创建页面模板
        header_footer = HeaderFooterCanvas(plan_data)
        
        def on_first_page(canvas, doc):
            header_footer.draw_header(canvas, doc)
            header_footer.draw_footer(canvas, doc)
        
        def on_later_pages(canvas, doc):
            header_footer.draw_header(canvas, doc)
            header_footer.draw_footer(canvas, doc)
        
        # 创建框架
        frame = Frame(
            self.left_margin, 
            self.bottom_margin + 1*cm,
            self.page_width - self.left_margin - self.right_margin,
            self.page_height - self.top_margin - self.bottom_margin - 2*cm,
            leftPadding=0,
            bottomPadding=0,
            rightPadding=0,
            topPadding=0
        )
        
        # 添加页面模板
        doc.addPageTemplates([
            PageTemplate(id='first', frames=[frame], onPage=on_first_page),
            PageTemplate(id='later', frames=[frame], onPage=on_later_pages)
        ])
        
        # 构建内容
        story = []
        self._add_title_section(story, plan_data)
        self._add_info_summary(story, plan_data)
        self._add_disclaimer(story)
        
        if analysis_data:
            self._add_nutrition_analysis_section(story, analysis_data)
        
        self._add_health_analysis_section(story, plan_data)
        self._add_diet_recommendations_section(story, plan_data)
        self._add_fitness_plan_section(story, plan_data)
        
        # 生成PDF
        doc.build(story)
        buffer.seek(0)
        return buffer.getvalue()
    
    def _add_title_section(self, story: List, plan_data: Dict[str, Any]):
        """添加主标题区域"""
        title = Paragraph("个性化健康方案报告", self.styles['MainTitle'])
        story.append(title)
        story.append(Spacer(1, 30))
    
    def _add_info_summary(self, story: List, plan_data: Dict[str, Any]):
        """添加信息摘要表 - 无边框的现代设计"""
        
        # 创建信息数据
        info_data = [
            ['生成时间', self._format_datetime(plan_data)],
            ['健康目标', plan_data.get('health_goal', '保持健康')],
            ['饮食需求', ', '.join(plan_data.get('dietary_needs', []))],
            ['方案ID', f"#{plan_data.get('plan_id', 'N/A')}"]
        ]
        
        # 创建表格 - 无边框设计
        table = Table(info_data, colWidths=[3*cm, 10*cm])
        table.setStyle(TableStyle([
            # 移除所有边框
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('ALIGN', (0, 0), (0, -1), 'LEFT'),
            ('ALIGN', (1, 0), (1, -1), 'LEFT'),
            
            # 标签列样式
            ('FONTNAME', (0, 0), (0, -1), self.chinese_font),
            ('FONTSIZE', (0, 0), (0, -1), 12),
            ('TEXTCOLOR', (0, 0), (0, -1), self.light_gray),
            
            # 值列样式
            ('FONTNAME', (1, 0), (1, -1), self.chinese_font),
            ('FONTSIZE', (1, 0), (1, -1), 12),
            ('TEXTCOLOR', (1, 0), (1, -1), black),
            
            # 行间距
            ('ROWBACKGROUNDS', (0, 0), (-1, -1), [white]),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
        ]))
        
        story.append(table)
        story.append(Spacer(1, 25))
    
    def _add_disclaimer(self, story: List):
        """添加免责声明 - 圆角背景块"""
        disclaimer_text = """
        本报告基于AI智能分析生成，为您提供个性化的营养建议、膳食规划和运动方案。
        请结合自身实际情况，在专业人士指导下合理使用本方案。
        """
        
        # 创建带背景的免责声明
        disclaimer = Paragraph(disclaimer_text.strip(), self.styles['Disclaimer'])
        
        # 使用表格创建背景效果
        disclaimer_table = Table([[disclaimer]], colWidths=[14*cm])
        disclaimer_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), self.bg_gray),
            ('PADDING', (0, 0), (-1, -1), 15),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        
        story.append(disclaimer_table)
        story.append(Spacer(1, 30))
    
    def _add_modern_section(self, story: List, title: str, content: str, icon: str = ""):
        """添加现代化设计的章节 - 完全重新设计"""
        
        # 创建现代化标题组件
        class ModernSectionTitle(Flowable):
            def __init__(self, title_text, icon, font_name, brand_blue, light_gray):
                self.title_text = title_text
                self.icon = icon
                self.font_name = font_name
                self.brand_blue = brand_blue
                self.light_gray = light_gray
                self.width = 15*cm
                self.height = 32
                
            def draw(self):
                # 绘制背景渐变效果（使用浅色背景）
                self.canv.setFillColor(HexColor('#F8FAFB'))
                self.canv.rect(0, 0, self.width, self.height, fill=1, stroke=0)
                
                # 绘制左侧装饰条
                self.canv.setFillColor(self.brand_blue)
                self.canv.rect(0, 0, 4, self.height, fill=1, stroke=0)
                
                # 绘制图标（如果有）
                if self.icon:
                    self.canv.setFont(self.font_name, 18)
                    self.canv.setFillColor(self.brand_blue)
                    self.canv.drawString(12, 8, self.icon)
                
                # 绘制标题文字
                self.canv.setFont(self.font_name, 16)
                self.canv.setFillColor(self.brand_blue)
                title_x = 35 if self.icon else 12
                self.canv.drawString(title_x, 8, self.title_text)
        
        # 添加标题
        title_flowable = ModernSectionTitle(title, icon, self.chinese_font, self.brand_blue, self.light_gray)
        story.append(title_flowable)
        story.append(Spacer(1, 16))
        
        # 创建现代化内容容器
        if content:
            class ModernContentCard(Flowable):
                def __init__(self, content_elements, width, brand_blue, light_gray):
                    self.content_elements = content_elements
                    self.width = width
                    self.brand_blue = brand_blue
                    self.light_gray = light_gray
                    # 计算高度
                    self.height = self._calculate_height()
                    
                def _calculate_height(self):
                    # 基础高度计算
                    base_height = 40  # 基础padding
                    for element in self.content_elements:
                        if hasattr(element, 'height'):
                            base_height += element.height + 8
                        else:
                            base_height += 20  # 默认行高
                    return base_height
                    
                def draw(self):
                    # 绘制卡片背景
                    self.canv.setFillColor(white)
                    self.canv.roundRect(0, 0, self.width, self.height, 8, fill=1, stroke=0)
                    
                    # 绘制微妙的阴影效果
                    self.canv.setFillColor(HexColor('#E5E7EB'))
                    self.canv.roundRect(2, -2, self.width, self.height, 8, fill=1, stroke=0)
                    
                    # 重新绘制主卡片
                    self.canv.setFillColor(white)
                    self.canv.roundRect(0, 0, self.width, self.height, 8, fill=1, stroke=0)
            
            # 处理内容，使用更智能的样式分配
            highlighted_content = self._highlight_keywords(content)
            paragraphs = highlighted_content.split('\n\n')
            
            for para in paragraphs:
                if para.strip():
                    if para.strip().startswith('•') or para.strip().startswith('■'):
                        # 列表项
                        clean_text = para.strip().lstrip('•■').strip()
                        bullet_text = f"• {clean_text}"
                        story.append(Paragraph(bullet_text, self.styles['BulletItem']))
                    elif any(emoji in para for emoji in ['🎯', '🍽️', '📋', '💡', '📚', '💪', '⚠️', '🔥', '🥩', '🥑', '🍞']):
                        # 带图标的介绍性段落
                        story.append(Paragraph(para.strip(), self.styles['SectionIntro']))
                    else:
                        # 普通内容段落
                        story.append(Paragraph(para.strip(), self.styles['CardContent']))
                    
                    # 添加适当的间距
                    story.append(Spacer(1, 8))
        
        story.append(Spacer(1, 24))
    
    def _highlight_keywords(self, text: str) -> str:
        """高亮关键词"""
        keywords = [
            '热量赤字', '优质蛋白质', '有氧运动', '力量训练', 
            '膳食纤维', '维生素', '矿物质', '抗氧化',
            '低脂', '高蛋白', '低糖', '全谷物'
        ]
        
        for keyword in keywords:
            if keyword in text:
                text = text.replace(keyword, f'<b>{keyword}</b>')
        
        return text
    
    def _add_nutrition_analysis_section(self, story: List, analysis_data: Dict[str, Any]):
        """添加营养分析章节 - 现代化重新设计"""
        
        # 创建结构化的营养分析内容
        content_parts = []
        
        if 'total_nutrition' in analysis_data:
            nutrition = analysis_data['total_nutrition']
            content_parts.append("基于您上传的食物图片，我们为您分析了详细的营养成分：")
            content_parts.append("")
            
            # 营养数据展示
            nutrition_items = [
                f"总热量：{nutrition.get('calories', 0):.1f} kcal",
                f"蛋白质：{nutrition.get('protein', 0):.1f} g",
                f"脂肪：{nutrition.get('fat', 0):.1f} g", 
                f"碳水化合物：{nutrition.get('carbohydrate', 0):.1f} g"
            ]
            
            for item in nutrition_items:
                content_parts.append(f"• {item}")
            content_parts.append("")
        
        if 'identified_foods' in analysis_data and analysis_data['identified_foods']:
            foods = '、'.join(analysis_data['identified_foods'])
            content_parts.append(f"识别的食物类型：{foods}")
            content_parts.append("")
        
        # 添加营养建议
        content_parts.append("营养师建议：")
        content_parts.append("• 保持营养均衡，确保蛋白质、脂肪、碳水化合物的合理比例")
        content_parts.append("• 注意控制总热量摄入，根据个人活动量调整饮食")
        content_parts.append("• 多样化食物选择，确保维生素和矿物质的充足摄入")
        
        if not content_parts:
            content_parts = ["暂无营养分析数据，请上传食物图片进行分析。"]
        
        content = "\n\n".join(content_parts)
        self._add_modern_section(story, "营养成分分析", content)
    
    def _add_health_analysis_section(self, story: List, plan_data: Dict[str, Any]):
        """添加健康分析章节 - 现代化重新设计"""
        
        # 获取健康分析内容
        health_analysis = plan_data.get('health_analysis', '')
        health_goal = plan_data.get('health_goal', '保持健康')
        dietary_needs = plan_data.get('dietary_needs', [])
        
        content_parts = []
        
        # 健康目标分析
        content_parts.append(f"您的健康目标：{health_goal}")
        content_parts.append("")
        
        # 饮食需求分析
        if dietary_needs:
            content_parts.append("个人饮食需求：")
            for need in dietary_needs:
                content_parts.append(f"• {need}")
            content_parts.append("")
        
        # 健康分析内容
        if health_analysis:
            content_parts.append("专业健康分析：")
            content_parts.append(health_analysis)
        else:
            content_parts.append("基础健康建议：")
            content_parts.append("• 保持规律的作息时间，确保充足睡眠")
            content_parts.append("• 均衡饮食，多吃新鲜蔬菜和水果")
            content_parts.append("• 适量运动，每周至少150分钟中等强度运动")
            content_parts.append("• 定期体检，关注身体健康指标")
        
        content = "\n\n".join(content_parts)
        self._add_modern_section(story, "健康分析与建议", content)
    
    def _add_diet_recommendations_section(self, story: List, plan_data: Dict[str, Any]):
        """添加膳食建议章节 - 现代化重新设计"""
        
        recommendations = plan_data.get('diet_recommendations', [])
        health_goal = plan_data.get('health_goal', '保持健康')
        
        content_parts = []
        
        # 个性化介绍
        content_parts.append(f"基于您的健康目标「{health_goal}」，我们为您精心定制了以下膳食建议：")
        content_parts.append("")
        
        if recommendations:
            content_parts.append("个性化食谱推荐：")
            for i, rec in enumerate(recommendations, 1):
                content_parts.append(f"• 推荐 {i}：{rec}")
            content_parts.append("")
        
        # 通用膳食指导
        content_parts.append("膳食指导原则：")
        content_parts.append("• 三餐定时定量，避免暴饮暴食")
        content_parts.append("• 增加蔬菜水果摄入，每日至少5种颜色")
        content_parts.append("• 选择优质蛋白质来源，如鱼类、豆类、瘦肉")
        content_parts.append("• 控制油盐糖摄入，选择健康烹饪方式")
        content_parts.append("• 充足饮水，每日1500-2000ml")
        
        content = "\n\n".join(content_parts)
        self._add_modern_section(story, "个性化食谱推荐", content)
    
    def _add_fitness_plan_section(self, story: List, plan_data: Dict[str, Any]):
        """添加运动方案章节 - 现代化重新设计"""
        
        fitness_plan = plan_data.get('fitness_plan', '')
        health_goal = plan_data.get('health_goal', '保持健康')
        
        content_parts = []
        
        # 运动目标介绍
        content_parts.append(f"结合您的健康目标「{health_goal}」，制定了科学的运动计划：")
        content_parts.append("")
        
        if fitness_plan:
            content_parts.append("个性化运动方案：")
            content_parts.append(fitness_plan)
            content_parts.append("")
        
        # 基础运动指导
        content_parts.append("运动指导建议：")
        content_parts.append("• 有氧运动：每周3-5次，每次30-45分钟")
        content_parts.append("• 力量训练：每周2-3次，针对主要肌群")
        content_parts.append("• 柔韧性训练：每日10-15分钟拉伸")
        content_parts.append("• 运动前充分热身，运动后适当放松")
        content_parts.append("")
        
        content_parts.append("运动注意事项：")
        content_parts.append("• 循序渐进，避免运动过量")
        content_parts.append("• 选择适合自己的运动强度")
        content_parts.append("• 运动中注意补水，及时休息")
        content_parts.append("• 如有不适，立即停止运动并咨询医生")
        
        content = "\n\n".join(content_parts)
        self._add_modern_section(story, "配套运动方案", content)


def generate_health_plan_pdf(plan_data: Dict[str, Any], analysis_data: Dict[str, Any] = None) -> bytes:
    """
    生成现代化健康方案PDF的便捷函数
    
    Args:
        plan_data: 个性化方案数据
        analysis_data: 营养分析数据（可选）
    
    Returns:
        bytes: PDF文件的二进制数据
    """
    generator = ModernHealthReportPDFGenerator()
    return generator.generate_health_report(plan_data, analysis_data)