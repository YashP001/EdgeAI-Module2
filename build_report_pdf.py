"""Generate the submission PDF using measured Markdown records and figures.

Run with the bundled Python runtime containing reportlab and pypdf.
Render the PDF with pdftoppm and inspect pages before delivery.
"""
from datetime import date
from html import escape
import json
from pathlib import Path
import re
import textwrap

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, Image, KeepTogether, Preformatted
from reportlab.lib.utils import ImageReader

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'output/pdf'
PAGE_WIDTH,PAGE_HEIGHT=A4
WIDTH=PAGE_WIDTH-96


def clean(text):
    for old,new in [('–','-'),('—','-'),('‑','-'),('’',"'"),('‘',"'"),('“','"'),('”','"'),('\u00a0',' ')]:
        text=text.replace(old,new)
    return text


def inline(text):
    text=re.sub(r'\[([^]]+)\]\(([^)]+)\)',r'\1 (\2)',clean(text))
    text=escape(text)
    text=re.sub(r'`([^`]+)`',r'<font face="Courier">\1</font>',text)
    text=re.sub(r'\*\*([^*]+)\*\*',r'<b>\1</b>',text)
    return text


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    for name,file in [('Body','arial.ttf'),('BodyBold','arialbd.ttf'),('BodyItalic','ariali.ttf')]:
        pdfmetrics.registerFont(TTFont(name,str(Path('C:/Windows/Fonts')/file)))
    pdfmetrics.registerFontFamily('Body',normal='Body',bold='BodyBold',italic='BodyItalic',boldItalic='BodyBold')
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name='ReportBody',fontName='Body',fontSize=9.3,leading=13,spaceAfter=7,splitLongWords=True))
    styles.add(ParagraphStyle(name='ReportH1',fontName='BodyBold',fontSize=17,leading=21,spaceAfter=14,keepWithNext=True,textColor=colors.HexColor('#16324f')))
    styles.add(ParagraphStyle(name='ReportH2',fontName='BodyBold',fontSize=11,leading=15,spaceBefore=10,spaceAfter=5,keepWithNext=True,textColor=colors.HexColor('#16324f')))
    styles.add(ParagraphStyle(name='Cell',fontName='Body',fontSize=7,leading=9,splitLongWords=True))
    styles.add(ParagraphStyle(name='Small',fontName='Body',fontSize=8,leading=11,spaceAfter=6))
    styles.add(ParagraphStyle(name='CoverTitle',fontName='BodyBold',fontSize=29,leading=34,spaceAfter=18,textColor=colors.HexColor('#16324f')))
    body=styles['ReportBody']
    story=[]
    def paragraph(text,style=body): return Paragraph(inline(text),style)
    def table(rows):
        count=max(map(len,rows))
        cells=[[Paragraph(inline(c),styles['Cell']) for c in row]+['']*(count-len(row)) for row in rows]
        item=Table(cells,colWidths=[WIDTH/count]*count,repeatRows=1,hAlign='LEFT')
        item.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e8eff5')),
            ('VALIGN',(0,0),(-1,-1),'TOP'),('GRID',(0,0),(-1,-1),.3,colors.HexColor('#cbd5df')),
            ('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),
            ('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
        return item
    def markdown(path):
        lines=path.read_text(encoding='utf-8').splitlines(); index=0
        while index<len(lines):
            line=lines[index].strip()
            if not line: index+=1; continue
            if line.startswith('```'):
                block=[]; index+=1
                while index<len(lines) and not lines[index].strip().startswith('```'):
                    block.extend(textwrap.wrap(clean(lines[index]),width=104,replace_whitespace=False,drop_whitespace=False) or [''])
                    index+=1
                story.append(Preformatted('\n'.join(block),ParagraphStyle('Code',fontName='Courier',fontSize=7.6,leading=10,spaceAfter=9)))
                index+=1; continue
            if line.startswith('|'):
                rows=[]
                while index<len(lines) and lines[index].strip().startswith('|'):
                    cells=[c.strip() for c in lines[index].strip().strip('|').split('|')]
                    if not all(re.fullmatch(r'[:\- ]+',c or ' ') for c in cells): rows.append(cells)
                    index+=1
                story.extend([table(rows),Spacer(1,9)]); continue
            if line.startswith('# '):
                story.append(paragraph(line[2:],styles['ReportH1'])); index+=1; continue
            if line.startswith('## '):
                story.append(paragraph(line[3:],styles['ReportH2'])); index+=1; continue
            if line.startswith('### '):
                story.append(paragraph(line[4:],styles['ReportH2'])); index+=1; continue
            if line.startswith('!['): index+=1; continue
            block=[line]; index+=1
            while index<len(lines) and lines[index].strip() and not lines[index].lstrip().startswith(('#','|','```','- ','![')):
                block.append(lines[index].strip()); index+=1
            story.append(paragraph(' '.join(block)))
    def figure(path,caption):
        if not path.exists(): return
        w,h=ImageReader(str(path)).getSize()
        scale=min(WIDTH/w,435/h)
        story.append(KeepTogether([paragraph(caption,styles['Small']),Image(str(path),width=w*scale,height=h*scale),Spacer(1,12)]))

    workflow_files=sorted((ROOT/'results').glob('uart_workflow_*/workflow.json'))
    completed=bool(workflow_files and json.loads(workflow_files[-1].read_text())['complete'])
    physical_path=ROOT/'results/final_power_cycle.json'
    physical=physical_path.exists() and json.loads(physical_path.read_text()).get('passed',False)
    status='Measured submission report' if completed and physical else 'Working report - final checks in progress'
    story.extend([Spacer(1,54),paragraph("The Doorbell's Ears",styles['CoverTitle']),
        paragraph('AI255TBD Edge AI | Module 2',styles['ReportH1']),
        paragraph('Team 4 - EdgeX',styles['ReportH1']),paragraph(status),Spacer(1,14),
        paragraph('Priyanshi Gupta | Swayam Goyal | Yash Bhalotia | Yash Purwar'),
        paragraph('Measurements: 19-20 November 2026. Submission deadline: Monday, 30 November 2026.'),
        Spacer(1,20),paragraph('What this report contains',styles['ReportH2']),
        paragraph('Five mission records using the required eight headings; measured failures and fixes; the data card; a one-page client commitment; team responsibilities and reflection; and an explicit LLM assistance record.'),
        paragraph('Every Team 4 audio clip is retained. Every returned feature row is saved, including ambiguous clip-boundary rows. Loss is exposed through counts, CRCs and original sample positions.'),
        paragraph('The working scripts and raw JSON/CSV/NPZ artifacts accompany this report. Claims are limited to the measured board, host, cable, firmware and finite trials. Synthetic speech accuracy is not a claim of real doorbell recognition performance.'),PageBreak()])
    if (ROOT/'COMMITMENT_MEMO.md').exists():
        markdown(ROOT/'COMMITMENT_MEMO.md'); story.append(PageBreak())
    missions=[
        (ROOT/'results/mission1/MISSION1_WORKING_RECORD.md',[(ROOT/'results/mission1/throughput_vs_baud.png','Figure 1. Received throughput; lossy trials are explicitly marked.'),(ROOT/'results/mission1/packet_size_comparison.png','Figure 2. Packet-size comparison with native USB burst failures retained.')]),
        (ROOT/'results/mission2/MISSION2_WORKING_RECORD.md',[(ROOT/'results/mission2/aliasing_spectra.png','Figure 3. Team 4 silence: the original whine, its 8 kHz alias, and filtering before decimation.'),(ROOT/'results/mission2/quantisation_sqnr.png','Figure 4. Measured word/silence SQNR and the scale trade-off.')]),
        (ROOT/'results/mission3/MISSION3_WORKING_RECORD.md',[(ROOT/'results/mission3/six_class_logmel.png','Figure 5. Original filtered 16 kHz laptop log-mel examples, one from each class.')]),
        (ROOT/'results/MISSION4_WORKING_RECORD.md',[]),
        (ROOT/'results/MISSION5_WORKING_RECORD.md',[(p,'Board minus original filtered laptop features: '+p.stem.replace('_difference_heatmap','')) for p in sorted((ROOT/'results/mission5').glob('*_difference_heatmap.png'))])]
    for path,figures in missions:
        markdown(path)
        for picture,caption in figures: figure(picture,caption)
        story.append(PageBreak())
    markdown(ROOT/'data_card.md'); story.append(PageBreak())
    markdown(ROOT/'TEAM_REFLECTION.md'); story.append(PageBreak())
    if (ROOT/'LLM_LOG.md').exists(): markdown(ROOT/'LLM_LOG.md')
    if story and isinstance(story[-1],PageBreak): story.pop()
    def page(canvas,doc):
        canvas.saveState(); canvas.setFont('Body',8); canvas.setFillColor(colors.HexColor('#536579'))
        canvas.drawString(48,27,'Team 04 - EdgeX | Module 2')
        canvas.drawRightString(PAGE_WIDTH-48,27,str(doc.page))
        canvas.restoreState()
    target=OUT/'team_04_module2_report.pdf'
    doc=SimpleDocTemplate(str(target),pagesize=A4,rightMargin=48,leftMargin=48,topMargin=43,bottomMargin=43,
                         title="Team 04 - The Doorbell's Ears",author='Team 4 - EdgeX')
    doc.build(story,onFirstPage=page,onLaterPages=page)
    from pypdf import PdfReader
    reader=PdfReader(target)
    text='\n'.join(p.extract_text() or '' for p in reader.pages)
    required=['Mission 1','Mission 2','Mission 3','Mission 4','Mission 5','Aim','Background','Prediction','Method','Observations','Analysis','What we learnt','LLM log']
    assert all(item in text for item in required)
    for i,p in enumerate(reader.pages): assert len(p.extract_text() or '')>25, f'Unexpected empty page {i+1}'
    audit=dict(pages=len(reader.pages),required_headings_present=True,workflow_complete=completed,final_power_cycle=physical,
               visually_verified=False,output=str(target))
    (OUT/'pdf_validation.json').write_text(json.dumps(audit,indent=2))
    print(json.dumps(audit,indent=2))


if __name__=='__main__': main()
