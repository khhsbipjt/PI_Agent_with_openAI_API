"""
PDF Report Generator - Creates comprehensive PDF reports from research results
"""
from typing import Dict, Any, List, Optional
from datetime import datetime
import os
import base64
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, mm
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, 
    PageBreak, Image, ListFlowable, ListItem, HRFlowable
)
from reportlab.graphics.shapes import Drawing, Rect, String, Line
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics.charts.barcharts import VerticalBarChart


class PDFReportGenerator:
    """
    Generates comprehensive PDF reports from life science research results.
    """
    
    def __init__(self, output_dir: str = "reports"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
        # Page setup
        self.page_size = A4
        self.page_width, self.page_height = self.page_size
        
        # Initialize styles
        self.styles = getSampleStyleSheet()
        self._create_custom_styles()
    
    def _create_custom_styles(self):
        """Create custom paragraph styles"""
        
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=30,
            alignment=TA_CENTER
        ))
        
        # Subtitle style
        self.styles.add(ParagraphStyle(
            name='CustomSubtitle',
            parent=self.styles['Normal'],
            fontSize=12,
            textColor=colors.HexColor('#7f8c8d'),
            spaceAfter=20,
            alignment=TA_CENTER
        ))
        
        # Section header style
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading1'],
            fontSize=16,
            textColor=colors.HexColor('#2c3e50'),
            spaceBefore=20,
            spaceAfter=12,
            borderWidth=0,
            borderColor=colors.HexColor('#3498db'),
            borderPadding=5
        ))
        
        # Subsection header style
        self.styles.add(ParagraphStyle(
            name='SubsectionHeader',
            parent=self.styles['Heading2'],
            fontSize=13,
            textColor=colors.HexColor('#34495e'),
            spaceBefore=15,
            spaceAfter=8
        ))
        
        # Custom body text style (BodyText already exists in default styles)
        self.styles.add(ParagraphStyle(
            name='CustomBodyText',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#2c3e50'),
            alignment=TA_JUSTIFY,
            spaceAfter=8,
            leading=14
        ))
        
        # Highlight box style
        self.styles.add(ParagraphStyle(
            name='Highlight',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#2c3e50'),
            backColor=colors.HexColor('#ecf0f1'),
            borderWidth=1,
            borderColor=colors.HexColor('#bdc3c7'),
            borderPadding=10,
            spaceAfter=10
        ))
        
        # Quote style
        self.styles.add(ParagraphStyle(
            name='Quote',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#7f8c8d'),
            leftIndent=20,
            rightIndent=20,
            spaceAfter=10,
            fontName='Helvetica-Oblique'
        ))
        
        # Table header style
        self.styles.add(ParagraphStyle(
            name='TableHeader',
            parent=self.styles['Normal'],
            fontSize=9,
            textColor=colors.white,
            alignment=TA_CENTER
        ))
        
        # Table cell style with word wrap
        self.styles.add(ParagraphStyle(
            name='TableCell',
            parent=self.styles['Normal'],
            fontSize=9,
            textColor=colors.HexColor('#2c3e50'),
            alignment=TA_LEFT,
            wordWrap='CJK',
            leading=11
        ))
    
    def generate_report(self, research_data: Dict[str, Any], 
                       filename: Optional[str] = None) -> str:
        """
        Generate a comprehensive PDF report from research data.
        
        Args:
            research_data: Complete research results from orchestrator
            filename: Optional custom filename
            
        Returns:
            Path to generated PDF file
        """
        # Generate filename
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"research_report_{timestamp}.pdf"
        
        if not filename.endswith('.pdf'):
            filename += '.pdf'
        
        output_path = os.path.join(self.output_dir, filename)
        
        # Create document
        doc = SimpleDocTemplate(
            output_path,
            pagesize=self.page_size,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=0.75*inch,
            bottomMargin=0.75*inch
        )
        
        # Build content
        story = []
        
        # Extract context data with safe defaults
        if not research_data:
            research_data = {}
        context = research_data.get("context", {}) or {}
        final_summary = research_data.get("final_summary", {}) or {}
        
        # Title page
        story.extend(self._create_title_page(context))
        
        # Executive summary
        story.extend(self._create_executive_summary(final_summary, context))
        
        # Problem decomposition
        story.extend(self._create_problem_decomposition_section(context))
        
        # Literature findings
        story.extend(self._create_literature_section(context))
        
        # Knowledge graph
        story.extend(self._create_knowledge_graph_section(context))
        
        # Hypotheses
        story.extend(self._create_hypotheses_section(context))
        
        # Validation results
        story.extend(self._create_validation_section(context))
        
        # Recommendations
        story.extend(self._create_recommendations_section(final_summary, context))
        
        # Appendix
        story.extend(self._create_appendix(context))
        
        # Build PDF
        doc.build(story, onFirstPage=self._add_page_header, 
                  onLaterPages=self._add_page_header)
        
        return output_path
    
    def _add_page_header(self, canvas, doc):
        """Add header and footer to each page"""
        canvas.saveState()
        
        # Header line
        canvas.setStrokeColor(colors.HexColor('#3498db'))
        canvas.setLineWidth(2)
        canvas.line(doc.leftMargin, self.page_height - 0.5*inch, 
                   self.page_width - doc.rightMargin, self.page_height - 0.5*inch)
        
        # Footer
        canvas.setFont('Helvetica', 8)
        canvas.setFillColor(colors.HexColor('#7f8c8d'))
        
        # Page number
        page_num = canvas.getPageNumber()
        canvas.drawCentredString(self.page_width / 2, 0.4*inch, f"Page {page_num}")
        
        # Generated date
        date_str = datetime.now().strftime("%Y-%m-%d %H:%M")
        canvas.drawString(doc.leftMargin, 0.4*inch, f"Generated: {date_str}")
        
        # Branding
        canvas.drawRightString(self.page_width - doc.rightMargin, 0.4*inch, 
                              "Life Science Research Agent")
        
        canvas.restoreState()
    
    def _create_verdict_box(self, verdict_data: Dict[str, Any], context: Dict[str, Any]) -> List:
        """Create a prominent verdict box showing whether user's hypothesis is supported"""
        story = []
        
        # Safe access with defaults
        if not verdict_data:
            verdict_data = {}
        if not context:
            context = {}
            
        verdict = verdict_data.get("verdict", "UNCERTAIN") or "UNCERTAIN"
        # Use possibility_score (intuitive: high = likely, low = unlikely)
        possibility_score = verdict_data.get("possibility_score", 50) or 50
        summary = verdict_data.get("verdict_summary", "") or ""
        explanation = verdict_data.get("detailed_explanation", "") or ""
        recommendation = verdict_data.get("recommendation", "") or ""
        
        # Determine colors and text based on possibility score (intuitive!)
        if possibility_score >= 70:
            bg_color = colors.HexColor('#d4edda')  # Light green
            border_color = colors.HexColor('#28a745')  # Green
            icon = "✅"
            verdict_text = "LIKELY POSSIBLE"
        elif possibility_score >= 40:
            bg_color = colors.HexColor('#fff3cd')  # Light yellow
            border_color = colors.HexColor('#ffc107')  # Yellow
            icon = "⚠️"
            verdict_text = "UNCERTAIN"
        else:
            bg_color = colors.HexColor('#f8d7da')  # Light red
            border_color = colors.HexColor('#dc3545')  # Red
            icon = "❌"
            verdict_text = "UNLIKELY / NOT POSSIBLE"
        
        # Create verdict box style
        verdict_style = ParagraphStyle(
            'VerdictTitle',
            parent=self.styles['Normal'],
            fontSize=16,
            textColor=border_color,
            alignment=TA_CENTER,
            spaceAfter=5
        )
        
        # Original hypothesis reminder
        original_query = context.get("original_query", "")
        story.append(Paragraph(
            f"<b>Your Research Question:</b> {original_query}",
            self.styles['CustomBodyText']
        ))
        story.append(Spacer(1, 0.15*inch))
        
        # Verdict header
        story.append(Paragraph(f"<b>{icon} {verdict_text}</b>", verdict_style))
        
        # POSSIBILITY SCORE - intuitive: high = likely, low = unlikely
        score_style = ParagraphStyle(
            'PossibilityScore',
            parent=self.styles['Normal'],
            fontSize=14,
            textColor=border_color,
            alignment=TA_CENTER
        )
        story.append(Paragraph(f"<b>Possibility Score: {possibility_score}%</b>", score_style))
        story.append(Spacer(1, 0.05*inch))
        
        # Score explanation
        if possibility_score >= 70:
            score_explanation = "High possibility - Strong evidence supports this hypothesis"
        elif possibility_score >= 40:
            score_explanation = "Uncertain - Mixed or insufficient evidence"
        else:
            score_explanation = "Low possibility - Evidence contradicts this hypothesis"
        story.append(Paragraph(f"<i>{score_explanation}</i>", self.styles['CustomBodyText']))
        
        # Possibility factors breakdown if available
        poss_factors = verdict_data.get("possibility_factors", {})
        if poss_factors:
            factors_text = []
            for factor, data in poss_factors.items():
                if isinstance(data, dict):
                    score = data.get("score", 0)
                    factors_text.append(f"{factor.replace('_', ' ').title()}: {score}/25")
            if factors_text:
                story.append(Paragraph(f"<i>{' | '.join(factors_text)}</i>", self.styles['CustomBodyText']))
        
        story.append(Spacer(1, 0.1*inch))
        
        # Verdict summary in highlight box
        if summary:
            story.append(Paragraph(f"<b>{summary}</b>", self.styles['Highlight']))
        
        # If hypothesis is UNLIKELY - show why clearly
        if_unlikely = verdict_data.get("if_hypothesis_is_unlikely", {})
        if if_unlikely and possibility_score < 40:
            story.append(Spacer(1, 0.15*inch))
            story.append(Paragraph("<b>⚠️ Why This Hypothesis Has Low Possibility:</b>", self.styles['SubsectionHeader']))
            
            why_fails = if_unlikely.get("why_it_fails", "")
            if why_fails:
                story.append(Paragraph(why_fails, self.styles['CustomBodyText']))
            
            key_contradictions = if_unlikely.get("key_contradictions", [])
            if key_contradictions:
                story.append(Paragraph("<b>Key Contradictions:</b>", self.styles['CustomBodyText']))
                for contradiction in key_contradictions[:5]:
                    story.append(Paragraph(f"✗ {contradiction}", self.styles['CustomBodyText']))
            
            what_instead = if_unlikely.get("what_evidence_shows_instead", "")
            if what_instead:
                story.append(Paragraph(f"<b>What Evidence Actually Shows:</b> {what_instead}", self.styles['CustomBodyText']))
        
        # Detailed explanation
        if explanation:
            story.append(Paragraph("<b>Detailed Analysis:</b>", self.styles['SubsectionHeader']))
            story.append(Paragraph(explanation, self.styles['CustomBodyText']))
        
        # Evidence breakdown by sub-problem
        evidence_breakdown = verdict_data.get("evidence_breakdown", {})
        sub_problem_analysis = evidence_breakdown.get("sub_problem_analysis", [])
        if sub_problem_analysis:
            story.append(Spacer(1, 0.15*inch))
            story.append(Paragraph("<b>Evidence Breakdown by Research Question:</b>", self.styles['SubsectionHeader']))
            
            for sp in sub_problem_analysis[:8]:
                if not sp:
                    continue
                
                # Get possibility score for this sub-problem (intuitive!)
                sp_score = sp.get("possibility_score", 50)
                
                # Color code by possibility score
                if sp_score >= 60:
                    icon = "✅"
                elif sp_score >= 40:
                    icon = "➖"
                else:
                    icon = "❌"
                
                # Display sub-problem with possibility score (intuitive!)
                sp_text = f"<b>{icon} {sp.get('sub_problem', 'Sub-problem')}:</b> Possibility: {sp_score}%"
                story.append(Paragraph(sp_text, self.styles['CustomBodyText']))
                
                finding = sp.get("finding", "")
                if finding:
                    story.append(Paragraph(f"<i>Finding: {finding}</i>", self.styles['Quote']))
                
                explanation_sp = sp.get("explanation", "")
                if explanation_sp:
                    story.append(Paragraph(f"→ {explanation_sp}", self.styles['CustomBodyText']))
                
                story.append(Spacer(1, 0.05*inch))
        
        # Supporting evidence with details
        supporting_detailed = evidence_breakdown.get("supporting_evidence", [])
        if supporting_detailed:
            story.append(Paragraph("<b>Supporting Evidence:</b>", self.styles['SubsectionHeader']))
            for ev in supporting_detailed[:5]:
                if isinstance(ev, dict):
                    strength = ev.get("strength", "moderate")
                    story.append(Paragraph(
                        f"✓ <b>[{strength.upper()}]</b> {ev.get('evidence', '')}",
                        self.styles['CustomBodyText']
                    ))
                    if ev.get("explanation"):
                        story.append(Paragraph(f"  → {ev.get('explanation')}", self.styles['Quote']))
                else:
                    story.append(Paragraph(f"✓ {ev}", self.styles['CustomBodyText']))
        
        # Contradicting evidence with details
        contradicting_detailed = evidence_breakdown.get("contradicting_evidence", [])
        if contradicting_detailed:
            story.append(Paragraph("<b>Contradicting Evidence:</b>", self.styles['SubsectionHeader']))
            for ev in contradicting_detailed[:5]:
                if isinstance(ev, dict):
                    strength = ev.get("strength", "moderate")
                    story.append(Paragraph(
                        f"✗ <b>[{strength.upper()}]</b> {ev.get('evidence', '')}",
                        self.styles['CustomBodyText']
                    ))
                    if ev.get("explanation"):
                        story.append(Paragraph(f"  → {ev.get('explanation')}", self.styles['Quote']))
                else:
                    story.append(Paragraph(f"✗ {ev}", self.styles['CustomBodyText']))
        
        # Simple lists if no detailed breakdown
        if not supporting_detailed:
            supporting = verdict_data.get("supporting_evidence", [])
            if supporting:
                story.append(Paragraph("<b>Supporting Evidence:</b>", self.styles['CustomBodyText']))
                for ev in supporting[:5]:
                    story.append(Paragraph(f"✓ {ev}", self.styles['CustomBodyText']))
        
        if not contradicting_detailed:
            contradicting = verdict_data.get("contradicting_evidence", [])
            if contradicting:
                story.append(Paragraph("<b>Contradicting Evidence:</b>", self.styles['CustomBodyText']))
                for ev in contradicting[:5]:
                    story.append(Paragraph(f"✗ {ev}", self.styles['CustomBodyText']))
        
        # Scientific consensus
        consensus = verdict_data.get("scientific_consensus", {})
        if consensus and consensus.get("alignment"):
            story.append(Spacer(1, 0.1*inch))
            alignment = consensus.get("alignment", "")
            story.append(Paragraph(
                f"<b>Scientific Consensus:</b> {alignment.replace('_', ' ')}",
                self.styles['CustomBodyText']
            ))
            if consensus.get("explanation"):
                story.append(Paragraph(consensus.get("explanation"), self.styles['Quote']))
        
        # Key caveats
        caveats = verdict_data.get("key_caveats", [])
        if caveats:
            story.append(Paragraph("<b>Important Caveats:</b>", self.styles['CustomBodyText']))
            for caveat in caveats[:3]:
                story.append(Paragraph(f"• {caveat}", self.styles['CustomBodyText']))
        
        # Recommendation
        if recommendation:
            story.append(Spacer(1, 0.1*inch))
            story.append(Paragraph(f"<b>Recommendation:</b> {recommendation}", self.styles['Highlight']))
        
        return story
    
    def _create_title_page(self, context: Dict[str, Any]) -> List:
        """Create title page"""
        story = []
        
        # Add vertical space
        story.append(Spacer(1, 2*inch))
        
        # Main title
        story.append(Paragraph("🧬 Life Science Research Report", self.styles['CustomTitle']))
        
        # Subtitle
        story.append(Paragraph("AI-Powered Scientific Analysis", self.styles['CustomSubtitle']))
        
        story.append(Spacer(1, 0.5*inch))
        
        # Research question box
        query = context.get("original_query", "No query provided")
        story.append(Paragraph("<b>Research Question:</b>", self.styles['SubsectionHeader']))
        story.append(Paragraph(query, self.styles['Highlight']))
        
        story.append(Spacer(1, 0.5*inch))
        
        # Metadata table
        metadata = context.get("metadata", {})
        start_time = metadata.get("start_time", "N/A")
        end_time = metadata.get("end_time", "N/A")
        
        meta_data = [
            ["Report Generated:", datetime.now().strftime("%B %d, %Y at %H:%M")],
            ["Analysis Started:", start_time[:19].replace("T", " ") if start_time != "N/A" else "N/A"],
            ["Analysis Completed:", end_time[:19].replace("T", " ") if end_time != "N/A" else "N/A"],
            ["Sub-problems Analyzed:", str(len(context.get("sub_problems", [])))],
            ["Hypotheses Generated:", str(len(context.get("hypotheses", [])))],
        ]
        
        meta_table = Table(meta_data, colWidths=[2*inch, 3*inch])
        meta_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#2c3e50')),
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('ALIGN', (1, 0), (1, -1), 'LEFT'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        story.append(meta_table)
        
        story.append(PageBreak())
        
        return story
    
    def _create_executive_summary(self, final_summary: Dict[str, Any], 
                                   context: Dict[str, Any]) -> List:
        """Create executive summary section"""
        story = []
        
        story.append(Paragraph("1. Executive Summary", self.styles['SectionHeader']))
        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#3498db')))
        story.append(Spacer(1, 0.2*inch))
        
        # HYPOTHESIS VERDICT - Most important part!
        verdict_data = final_summary.get("hypothesis_verdict", {}) if final_summary else {}
        if verdict_data and isinstance(verdict_data, dict):
            story.extend(self._create_verdict_box(verdict_data, context))
            story.append(Spacer(1, 0.3*inch))
        
        # Main summary
        exec_summary = final_summary.get("executive_summary", "No summary available.") if final_summary else "No summary available."
        story.append(Paragraph(exec_summary, self.styles['CustomBodyText']))
        
        story.append(Spacer(1, 0.2*inch))
        
        # Key findings
        key_findings = final_summary.get("key_findings", [])
        if key_findings:
            story.append(Paragraph("Key Findings", self.styles['SubsectionHeader']))
            
            findings_items = []
            for finding in key_findings[:5]:
                if isinstance(finding, dict):
                    text = f"<b>{finding.get('finding', '')}</b>: {finding.get('significance', '')}"
                else:
                    text = str(finding)
                findings_items.append(ListItem(Paragraph(text, self.styles['CustomBodyText'])))
            
            story.append(ListFlowable(findings_items, bulletType='bullet'))
        
        story.append(Spacer(1, 0.2*inch))
        
        # Conclusions
        conclusions = final_summary.get("conclusions", "")
        if conclusions:
            story.append(Paragraph("Conclusions", self.styles['SubsectionHeader']))
            story.append(Paragraph(conclusions, self.styles['CustomBodyText']))
        
        story.append(PageBreak())
        
        return story
    
    def _create_problem_decomposition_section(self, context: Dict[str, Any]) -> List:
        """Create problem decomposition section"""
        story = []
        
        story.append(Paragraph("2. Problem Decomposition", self.styles['SectionHeader']))
        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#3498db')))
        story.append(Spacer(1, 0.2*inch))
        
        metadata = context.get("metadata", {})
        
        # Problem type and complexity
        problem_type = metadata.get("problem_type", "Not specified")
        complexity = metadata.get("complexity_level", "Not specified")
        
        story.append(Paragraph(
            f"<b>Problem Type:</b> {problem_type} | <b>Complexity:</b> {complexity}",
            self.styles['CustomBodyText']
        ))
        
        story.append(Spacer(1, 0.15*inch))
        
        # Research domains
        domains = metadata.get("research_domains", [])
        if domains:
            story.append(Paragraph("Research Domains", self.styles['SubsectionHeader']))
            story.append(Paragraph(", ".join(domains), self.styles['CustomBodyText']))
        
        # Key concepts
        key_concepts = metadata.get("key_concepts", [])
        if key_concepts:
            story.append(Paragraph("Key Concepts", self.styles['SubsectionHeader']))
            
            for concept in key_concepts[:10]:
                if isinstance(concept, dict):
                    name = concept.get("concept", "Unknown")
                    definition = concept.get("definition", "")
                    story.append(Paragraph(f"<b>{name}:</b> {definition}", self.styles['CustomBodyText']))
        
        # Sub-problems table
        sub_problems = context.get("sub_problems", [])
        if sub_problems:
            story.append(Paragraph("Identified Sub-problems", self.styles['SubsectionHeader']))
            
            table_data = [["#", "Sub-problem", "Priority", "Approach"]]
            
            for i, sp in enumerate(sub_problems[:10], 1):
                if isinstance(sp, dict):
                    table_data.append([
                        str(i),
                        Paragraph(sp.get("title", "Untitled"), self.styles['TableCell']),
                        sp.get("priority", "N/A"),
                        Paragraph(sp.get("research_approach", ""), self.styles['TableCell'])
                    ])
                else:
                    table_data.append([str(i), Paragraph(str(sp), self.styles['TableCell']), "N/A", ""])
            
            table = Table(table_data, colWidths=[0.4*inch, 2.2*inch, 0.7*inch, 2.4*inch], repeatRows=1)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                ('ALIGN', (0, 1), (0, -1), 'CENTER'),
                ('ALIGN', (2, 1), (2, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#bdc3c7')),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
            ]))
            story.append(table)
        
        story.append(PageBreak())
        
        return story
    
    def _create_literature_section(self, context: Dict[str, Any]) -> List:
        """Create literature findings section"""
        story = []
        
        story.append(Paragraph("3. Literature Research", self.styles['SectionHeader']))
        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#3498db')))
        story.append(Spacer(1, 0.2*inch))
        
        literature_findings = context.get("literature_findings", [])
        synthesis = context.get("metadata", {}).get("literature_synthesis", {})
        
        # Summary statistics
        total_articles = sum(
            len(f.get("pubmed_articles", [])) + len(f.get("semantic_scholar_articles", []))
            for f in literature_findings
        )
        
        story.append(Paragraph(
            f"<b>Total Articles Reviewed:</b> {total_articles} across {len(literature_findings)} research areas",
            self.styles['CustomBodyText']
        ))
        
        story.append(Spacer(1, 0.15*inch))
        
        # Key themes
        key_themes = synthesis.get("key_themes", [])
        if key_themes:
            story.append(Paragraph("Key Themes Identified", self.styles['SubsectionHeader']))
            
            for theme in key_themes[:5]:
                if isinstance(theme, dict):
                    theme_name = theme.get("theme", "")
                    description = theme.get("description", "")
                    story.append(Paragraph(f"<b>{theme_name}</b>", self.styles['CustomBodyText']))
                    story.append(Paragraph(description, self.styles['Quote']))
        
        # Research gaps
        research_gaps = synthesis.get("research_gaps", [])
        if research_gaps:
            story.append(Paragraph("Research Gaps Identified", self.styles['SubsectionHeader']))
            
            gap_items = []
            for gap in research_gaps[:5]:
                if isinstance(gap, dict):
                    gap_text = f"<b>{gap.get('gap', '')}</b>: {gap.get('importance', '')}"
                else:
                    gap_text = str(gap)
                gap_items.append(ListItem(Paragraph(gap_text, self.styles['CustomBodyText'])))
            
            story.append(ListFlowable(gap_items, bulletType='bullet'))
        
        # Key papers
        key_papers = synthesis.get("key_papers", [])
        if key_papers:
            story.append(Paragraph("Key Papers", self.styles['SubsectionHeader']))
            
            table_data = [["Title", "Significance"]]
            for paper in key_papers[:8]:
                if isinstance(paper, dict):
                    table_data.append([
                        Paragraph(paper.get("title", ""), self.styles['TableCell']),
                        Paragraph(paper.get("significance", ""), self.styles['TableCell'])
                    ])
            
            if len(table_data) > 1:
                table = Table(table_data, colWidths=[2.8*inch, 3*inch], repeatRows=1)
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 9),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#bdc3c7')),
                    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                    ('TOPPADDING', (0, 0), (-1, -1), 6),
                ]))
                story.append(table)
        
        story.append(PageBreak())
        
        return story
    
    def _create_knowledge_graph_section(self, context: Dict[str, Any]) -> List:
        """Create knowledge graph section"""
        story = []
        
        story.append(Paragraph("4. Knowledge Graph Analysis", self.styles['SectionHeader']))
        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#3498db')))
        story.append(Spacer(1, 0.2*inch))
        
        kg = context.get("knowledge_graph", {})
        stats = kg.get("statistics", {})
        analysis = kg.get("analysis", {})
        
        # Statistics
        story.append(Paragraph(
            f"<b>Total Entities:</b> {stats.get('total_nodes', 0)} | "
            f"<b>Total Relationships:</b> {stats.get('total_edges', 0)}",
            self.styles['CustomBodyText']
        ))
        
        story.append(Spacer(1, 0.15*inch))
        
        # Entity type distribution
        type_dist = analysis.get("entity_type_distribution", {})
        if type_dist:
            story.append(Paragraph("Entity Type Distribution", self.styles['SubsectionHeader']))
            
            table_data = [["Entity Type", "Count"]]
            for entity_type, count in sorted(type_dist.items(), key=lambda x: x[1], reverse=True):
                table_data.append([entity_type, str(count)])
            
            table = Table(table_data, colWidths=[2*inch, 1*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('ALIGN', (1, 0), (1, -1), 'CENTER'),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#bdc3c7')),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
            ]))
            story.append(table)
        
        story.append(Spacer(1, 0.15*inch))
        
        # Central entities
        central_entities = analysis.get("central_entities", [])
        if central_entities:
            story.append(Paragraph("Most Connected Entities", self.styles['SubsectionHeader']))
            
            table_data = [["Entity", "Type", "Connections"]]
            for entity in central_entities[:10]:
                table_data.append([
                    entity.get("name", ""),
                    entity.get("type", ""),
                    str(entity.get("degree", 0))
                ])
            
            table = Table(table_data, colWidths=[2.5*inch, 1.5*inch, 1*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('ALIGN', (2, 0), (2, -1), 'CENTER'),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#bdc3c7')),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
            ]))
            story.append(table)
        
        # Graph insights
        insights = analysis.get("insights", [])
        if insights:
            story.append(Paragraph("Key Insights", self.styles['SubsectionHeader']))
            for insight in insights:
                story.append(Paragraph(f"• {insight}", self.styles['CustomBodyText']))
        
        story.append(PageBreak())
        
        return story
    
    def _create_hypotheses_section(self, context: Dict[str, Any]) -> List:
        """Create hypotheses section"""
        story = []
        
        story.append(Paragraph("5. Generated Hypotheses", self.styles['SectionHeader']))
        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#3498db')))
        story.append(Spacer(1, 0.2*inch))
        
        hypotheses = context.get("hypotheses", [])
        
        if not hypotheses:
            story.append(Paragraph("No hypotheses were generated.", self.styles['CustomBodyText']))
            story.append(PageBreak())
            return story
        
        story.append(Paragraph(
            f"<b>Total Hypotheses Generated:</b> {len(hypotheses)}",
            self.styles['CustomBodyText']
        ))
        
        story.append(Spacer(1, 0.15*inch))
        
        for i, h in enumerate(hypotheses, 1):
            # Hypothesis header
            title = h.get("title", f"Hypothesis {i}")
            h_type = h.get("type", "N/A")
            
            story.append(Paragraph(
                f"<b>Hypothesis {i}:</b> {title}",
                self.styles['SubsectionHeader']
            ))
            
            # Confidence Score - prominently displayed
            confidence = h.get("confidence_score", "N/A")
            conf_interp = h.get("confidence_interpretation", "")
            
            # Color code based on confidence level
            if isinstance(confidence, (int, float)):
                if confidence >= 80:
                    conf_color = "#27ae60"  # Green
                elif confidence >= 60:
                    conf_color = "#f39c12"  # Orange
                elif confidence >= 40:
                    conf_color = "#e67e22"  # Dark orange
                else:
                    conf_color = "#e74c3c"  # Red
                conf_display = f"<font color='{conf_color}'><b>🎯 CONFIDENCE SCORE: {confidence}% ({conf_interp})</b></font>"
            else:
                conf_display = f"<b>🎯 CONFIDENCE SCORE:</b> {confidence}"
            
            story.append(Paragraph(conf_display, self.styles['CustomBodyText']))
            
            # Confidence breakdown if available
            breakdown = h.get("confidence_breakdown", {})
            if breakdown:
                breakdown_text = (
                    f"Evidence: {breakdown.get('evidence_strength', 'N/A')}/30 | "
                    f"Logic: {breakdown.get('logical_consistency', 'N/A')}/25 | "
                    f"Reproducibility: {breakdown.get('reproducibility_potential', 'N/A')}/25 | "
                    f"Consensus: {breakdown.get('expert_consensus_alignment', 'N/A')}/20"
                )
                story.append(Paragraph(f"<i>{breakdown_text}</i>", self.styles['CustomBodyText']))
            
            # Type and other scores
            novelty = h.get("novelty_score", "N/A")
            testability = h.get("testability_score", "N/A")
            impact = h.get("impact_score", "N/A")
            
            story.append(Paragraph(
                f"<i>Type: {h_type} | Novelty: {novelty}/10 | Testability: {testability}/10 | Impact: {impact}/10</i>",
                self.styles['CustomBodyText']
            ))
            
            # Statement
            statement = h.get("statement", "No statement provided")
            story.append(Paragraph(f"<b>Statement:</b> {statement}", self.styles['Highlight']))
            
            # Producibility Assessment
            producibility = h.get("producibility_assessment", "")
            if producibility:
                story.append(Paragraph(f"<b>Producibility:</b> {producibility}", self.styles['CustomBodyText']))
            
            # Rationale
            rationale = h.get("rationale", "")
            if rationale:
                story.append(Paragraph(f"<b>Rationale:</b> {rationale}", self.styles['CustomBodyText']))
            
            # Proposed experiments
            experiments = h.get("potential_experiments", [])
            if experiments:
                story.append(Paragraph("<b>Proposed Experiments:</b>", self.styles['CustomBodyText']))
                for exp in experiments[:3]:
                    if isinstance(exp, dict):
                        exp_text = f"• {exp.get('experiment', '')} ({exp.get('feasibility', 'N/A')} feasibility)"
                        story.append(Paragraph(exp_text, self.styles['CustomBodyText']))
            
            story.append(Spacer(1, 0.2*inch))
        
        story.append(PageBreak())
        
        return story
    
    def _create_validation_section(self, context: Dict[str, Any]) -> List:
        """Create validation results section"""
        story = []
        
        story.append(Paragraph("6. Hypothesis Validation", self.styles['SectionHeader']))
        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#3498db')))
        story.append(Spacer(1, 0.2*inch))
        
        validations = context.get("validation_results", [])
        
        if not validations:
            story.append(Paragraph("No validation results available.", self.styles['CustomBodyText']))
            story.append(PageBreak())
            return story
        
        # Summary table
        story.append(Paragraph("Validation Summary", self.styles['SubsectionHeader']))
        
        table_data = [["Hypothesis", "Trust", "Score", "Assessment", "Priority"]]
        
        for v in validations:
            trust_score = v.get("trust_score", "N/A")
            trust_display = f"{trust_score}%" if isinstance(trust_score, (int, float)) else trust_score
            table_data.append([
                Paragraph(v.get("hypothesis_title", ""), self.styles['TableCell']),
                trust_display,
                f"{v.get('overall_score', 'N/A')}/10",
                v.get("overall_assessment", "N/A"),
                str(v.get("priority_ranking", "N/A"))
            ])
        
        table = Table(table_data, colWidths=[2.2*inch, 0.6*inch, 0.6*inch, 1*inch, 0.7*inch], repeatRows=1)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#bdc3c7')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        story.append(table)
        
        story.append(Spacer(1, 0.2*inch))
        
        # Detailed validation for top hypotheses
        for v in validations[:3]:  # Top 3
            title = v.get("hypothesis_title", "Unknown")
            story.append(Paragraph(f"<b>{title}</b>", self.styles['SubsectionHeader']))
            
            # Trust Score prominently displayed
            trust = v.get("trust_score", "N/A")
            trust_interp = v.get("trust_interpretation", "")
            actionability = v.get("actionability", "")
            
            if isinstance(trust, (int, float)):
                if trust >= 75:
                    trust_color = "#27ae60"  # Green
                elif trust >= 50:
                    trust_color = "#f39c12"  # Orange
                else:
                    trust_color = "#e74c3c"  # Red
                trust_display = f"<font color='{trust_color}'><b>🔒 TRUST SCORE: {trust}% - {trust_interp}</b></font>"
            else:
                trust_display = f"<b>🔒 TRUST SCORE:</b> {trust}"
            
            story.append(Paragraph(trust_display, self.styles['CustomBodyText']))
            
            # Trust breakdown if available
            trust_breakdown = v.get("trust_breakdown", {})
            if trust_breakdown:
                breakdown_text = (
                    f"Evidence Quality: {trust_breakdown.get('evidence_quality', 'N/A')}/30 | "
                    f"Methodology: {trust_breakdown.get('methodology_soundness', 'N/A')}/25 | "
                    f"Reproducibility: {trust_breakdown.get('reproducibility_likelihood', 'N/A')}/25 | "
                    f"Peer Support: {trust_breakdown.get('peer_support', 'N/A')}/20"
                )
                story.append(Paragraph(f"<i>{breakdown_text}</i>", self.styles['CustomBodyText']))
            
            if actionability:
                story.append(Paragraph(f"<b>Actionability:</b> {actionability.upper()}", self.styles['CustomBodyText']))
            
            # Strengths
            strengths = v.get("strengths", [])
            if strengths:
                story.append(Paragraph("<b>Strengths:</b>", self.styles['CustomBodyText']))
                for s in strengths[:3]:
                    story.append(Paragraph(f"✓ {s}", self.styles['CustomBodyText']))
            
            # Weaknesses
            weaknesses = v.get("weaknesses", [])
            if weaknesses:
                story.append(Paragraph("<b>Weaknesses:</b>", self.styles['CustomBodyText']))
                for w in weaknesses[:3]:
                    story.append(Paragraph(f"✗ {w}", self.styles['CustomBodyText']))
            
            # Recommendations
            recommendations = v.get("recommendations", [])
            if recommendations:
                story.append(Paragraph("<b>Recommendations:</b>", self.styles['CustomBodyText']))
                for r in recommendations[:2]:
                    story.append(Paragraph(f"→ {r}", self.styles['CustomBodyText']))
            
            story.append(Spacer(1, 0.15*inch))
        
        story.append(PageBreak())
        
        return story
    
    def _create_recommendations_section(self, final_summary: Dict[str, Any], 
                                         context: Dict[str, Any]) -> List:
        """Create recommendations section"""
        story = []
        
        story.append(Paragraph("7. Recommendations & Next Steps", self.styles['SectionHeader']))
        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#3498db')))
        story.append(Spacer(1, 0.2*inch))
        
        # Recommended next steps
        next_steps = final_summary.get("recommended_next_steps", [])
        if next_steps:
            story.append(Paragraph("Recommended Next Steps", self.styles['SubsectionHeader']))
            
            for i, step in enumerate(next_steps, 1):
                if isinstance(step, dict):
                    step_text = step.get("step", "")
                    rationale = step.get("rationale", "")
                    timeline = step.get("timeline", "")
                    
                    story.append(Paragraph(f"<b>{i}. {step_text}</b>", self.styles['CustomBodyText']))
                    story.append(Paragraph(f"<i>Rationale: {rationale}</i>", self.styles['Quote']))
                    if timeline:
                        story.append(Paragraph(f"Timeline: {timeline}", self.styles['CustomBodyText']))
                else:
                    story.append(Paragraph(f"{i}. {step}", self.styles['CustomBodyText']))
                
                story.append(Spacer(1, 0.1*inch))
        
        # Research directions
        research_directions = context.get("metadata", {}).get("research_directions", [])
        if research_directions:
            story.append(Paragraph("Future Research Directions", self.styles['SubsectionHeader']))
            
            for direction in research_directions[:5]:
                if isinstance(direction, dict):
                    story.append(Paragraph(
                        f"<b>{direction.get('direction', '')}</b>: {direction.get('description', '')}",
                        self.styles['CustomBodyText']
                    ))
        
        # Limitations
        limitations = final_summary.get("limitations", [])
        if limitations:
            story.append(Paragraph("Study Limitations", self.styles['SubsectionHeader']))
            
            for limitation in limitations:
                story.append(Paragraph(f"• {limitation}", self.styles['CustomBodyText']))
        
        story.append(PageBreak())
        
        return story
    
    def _create_appendix(self, context: Dict[str, Any]) -> List:
        """Create appendix with additional details"""
        story = []
        
        story.append(Paragraph("Appendix: Source Details", self.styles['SectionHeader']))
        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#3498db')))
        story.append(Spacer(1, 0.2*inch))
        
        # Literature sources summary
        literature_findings = context.get("literature_findings", [])
        
        all_articles = []
        for finding in literature_findings:
            all_articles.extend(finding.get("pubmed_articles", []))
            all_articles.extend(finding.get("semantic_scholar_articles", []))
        
        if all_articles:
            story.append(Paragraph("Literature Sources", self.styles['SubsectionHeader']))
            
            # Create table for better formatting
            table_data = [["#", "Title", "Authors", "Year"]]
            
            for i, article in enumerate(all_articles[:20], 1):
                title = article.get("title", "Untitled")
                authors = article.get("authors", [])
                author_str = ", ".join(authors[:2])
                if len(authors) > 2:
                    author_str += " et al."
                year = article.get("year", "N/A")
                
                table_data.append([
                    str(i),
                    Paragraph(title, self.styles['TableCell']),
                    Paragraph(author_str, self.styles['TableCell']),
                    str(year)
                ])
            
            table = Table(table_data, colWidths=[0.4*inch, 3.2*inch, 1.6*inch, 0.5*inch], repeatRows=1)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 8),
                ('ALIGN', (0, 0), (0, -1), 'CENTER'),
                ('ALIGN', (3, 0), (3, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#bdc3c7')),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
                ('TOPPADDING', (0, 0), (-1, -1), 4),
            ]))
            story.append(table)
            
            if len(all_articles) > 20:
                story.append(Paragraph(
                    f"... and {len(all_articles) - 20} more articles",
                    self.styles['Quote']
                ))
        
        return story
