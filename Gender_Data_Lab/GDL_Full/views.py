# ===========================Django Importing different packages and libries============================================================
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout as django_logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.files.storage import FileSystemStorage
from django.conf import settings
from django.http import HttpResponse, JsonResponse,FileResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404
from .models import *
import os
import pandas as pd
import base64
from datetime import datetime
import json
from io import BytesIO
from docx import Document
from docx.shared import Inches
import openai
import matplotlib.pyplot as plt 
from .models import DataFileUpload
from  .import indicator_functions, intepretor, vars
from document_chat_agents import *
from django.http import JsonResponse
import pandas as pd
import openai
import json
from .viz_functions import *
from django.contrib import messages
from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import ContactForm
from . import vars
 
# ===== Constants and Paths  for dynamic file and path handling on views.py =====

# survey files path hanlding from vars.py and report and upload directory handling
path = vars.SURVEY_FILES_DIR
UPLOAD_DIR = os.path.join(settings.MEDIA_ROOT,'survey_files')
REPORTS_DIR = os.path.join(settings.MEDIA_ROOT, 'reports')

# EICV7 adjusted path
paths = vars.eicv7()


# ===== Gender_Data_Lab_App Views =====
#================= homepage or index page view ===============================
def index(request):
#===============================reading of reading data frame  and  turning them to JSON Format=============
    # read data frames from survey files directory for feeding the charts on the index page
    Survey = 'eicv7'
    data  = pd.read_stata(vars.lsf_2022())
    eicv4 = pd.read_stata(vars.eicv4())
    eicv5 = pd.read_stata(vars.eicv5())
    eicv7 = pd.read_stata(paths)

    #function call for the indicator functions to generate the charts for distribution by isic high level top 10 and formal employment
    isic = plot_distribution_by_isic_high_level_top10(data)
    formal = analyze_formal_employment(data)
    emp_ratio = plot_epr_separately(data) 
    lfs_dist_ag_sex = indicator_functions.lfs_indicator_4_table(data)
    lfs_edu_sex = indicator_functions.lfs_indicator_5_table(data)
    lfs_16_24 = indicator_functions.lfs_indicator_6_table(data)

    pop_struct = indicator_functions.population_structure_by_sex_five_year_group(eicv7)
    females_males = indicator_functions.females_per_100_males(eicv7, Survey)
    hh_heads = indicator_functions.sex_of_household_heads_tbl(eicv7, Survey)
    pop_struct = pop_struct.iloc[1:]
    females_males = females_males.iloc[1:, :6]
    hh_heads = hh_heads.iloc[3:, :4]

    chart_data = {
        'labels': isic.index.tolist(),
        'male': isic['Male'].tolist(),
        'female': isic['Female'].tolist(),
    }
    
    # Second chart (Formal)
    formal_data = {
        'labels': formal.index.tolist(),
        'male': formal['Male'].tolist(),
        'female': formal['Female'].tolist(),
    }

    emp_ration_data = {
        'labels': emp_ratio['attained'].tolist(),
        'male': emp_ratio['Male'].tolist(),
        'female': emp_ratio['Female'].tolist(),
    }

    pop_struct_data = {
        'labels': pop_struct['index'].tolist(),
        'male': pop_struct['Male (%)'].tolist(),
        'female': pop_struct['Female (%)'].tolist(),
    }

#=========================================== end of reading data frame  and  turning them to JSON Format=============
    return render(request, 'GDL_Full/index.html', {
                'pyramid_data':pop_struct_data,
                'chart_data': chart_data,
                'formal_data': formal_data,
                'emp_ratio':emp_ration_data,
    })
#======================================= end of index or homepage view ===============================================


# =====================================Indicator Search Views ========================================================
def indicator_search(request):
    sectors = IndicatorSector.objects.all().order_by('name')
    indicators = Indicator.objects.filter(is_active=True).order_by('sector__name', 'indicator_name')
    surveys = Survey.objects.all()
    return render(request, 'GDL_Full/indicator_search.html', {
        'surveys': surveys,
        'sectors': sectors,
        'indicators': indicators,
    })


# ===================================== End of Indicator Search Views ========================================================

#==================================== Survey Analysis View which is requireing to be loggen in by analyst user==================================================================
@login_required(login_url='custom_login')
def analyze_indicator(request, survey_id):
    # feeding all the surveys to the dropdown list from database to front page of analyst
    survey = Survey.objects.get(survey_id=survey_id)
    surveys = Survey.objects.all()  
    if request.method == 'POST':
        dataset = survey.file.url
        survey_name = survey.survey_name
        survey_phase = survey.survey_Phase
        selected_survey = f"{survey_name}{survey_phase}"
        # indicator = request.POST.get('indicator').strip().lower()
        
        dts = dataset.split('/')[-1]
        # direc = os.path.join(UPLOAD_DIR,dts)
        file_path = os.path.join(UPLOAD_DIR,dts)

        try:
            if dataset.endswith('.csv'):
                df = pd.read_csv(file_path)  
            if dataset.endswith('.dta'):
                df = pd.read_stata(file_path)
            if dataset.endswith(".xlsx") or dataset.endswith(".xls"):
                df = pd.read_excel(file_path)
                      
        except Exception as e:
            return HttpResponse(f"Error reading file: {e}", status=500)         
        # Check if the DataFrame is empty
        # if df.empty:
        #     return HttpResponse("The uploaded file is empty or not in the correct format.", status=400)            
        # # print(f'====== df columns ====== {df.columns}')
        # # print(f'====== df ====== {df.head()}')

        if survey_name.strip() == 'eicv':
            indicators = [
            'pop_struct', 'H_head_sex', 'females_100_males',
            'hh_marital_status', 'polygamous', 'poverty_level',
            'lfs_rate', 'lfs_age_group', 'Sex of the household heads by province, (EICV7)',
            'Age profile of Household heads (%of each category), EICV7', 'Percentage of household in informal unions by urban/rural and Province, (EICV7)',
            'Percentage of households in polygamous by area of residence and province, (EICV7)',
            'Poverty levels by sex of the household head (EICV7)', 'Type of habitat by sex of the household head (EICV7)',
            'Current occupancy status, by sex of the household head, (EICV7)', 'Main roofing material, by sex of the household head, (EICV7)',
            'Main construction material of exterior wall by sex of the household head, (EICV7)', 'Main floor material, by sex of household head, (EICV7)',
            'Main type of cooking fuel by sex of household head, (EICV7)', 'Main source of lighting by sex of household head, (EICV7)',
            'Households with internet access at home, (EICV7)', 'Improved drinking water source, Unimproved & other drinking water sources by sex of household head (EICV7)',
            'Households using improved sanitation, by type of sanitation used, by sex of household head, (EICV7)',
            'Percentage distribution of household heads by employment status according to sex of household head (EICV7)',
            'Workforce to population ratio by sex, age group and area of residence (EICV7)', 'Number of females per 100 males, by district, (EICV7)',
            'Sex of the Household-heads by district, (EICV7)', 'Percentage of Households in informal Unions, by district (EICV7)',
            'Distribution of workers by main occupation according to sex (EICV7)', 'Percentage distribution of working population by status in employment according to area of residence and sex (EICV7)',
            'Percentage distribution of working population by institutional sector according to sex and type of residence (EICV7)',
            'Distribution of workers by broad economic activity, according to level of education attained and sex (EICV7)',
            'Mean working hours per week by consumption quintiles and broad sector of economic activity and sex (EICV7)',
            'Percentage of population with health insurance by sex, (EICV7)',
            'Gender Parity Index (GPI) for primary and secondary school attendance for girls compared to boys by urban/rural, province, age groups and consumption quintile, (EICV7)',
            'Percentage of population aged 18 to 30 years who have ever attended tertiary education by sex, (EICV7)',
            'Percentage of individuals (6+) that have ever attended school by sex and District, (EICV7)', 'Population aged 5 years and above with disability, by sex, (EICV7)',
            'Percentage of population with health insurance by sex, (EICV7)',
            'Percentage of population with health insurance, by type of insurance and by sex, (EICV7)',
            'Net and gross attendance rates in primary school by urban/rural, province, and consumption quintile, (EICV7)',
            'Distribution of population aged 3 and above by level of education attended by area of residence and sex (EICV7)',
            'Net and Gross Attendance Rate in secondary school, by District, (EICV7)', 'Ownership of household ICT tools by sex of household head (EICV7)',
            'Literacy rate (%) of population aged 15 and above, according to urban/rural, province, consumption quintile and sex, (EICV7)',
            'Computer literacy rate (%) of population aged 15 and above, according to urban/rural, province, consumption quintile and sex, (EICV7)'
            ]

            results = []
            document = Document()
            document.add_heading('All Indicator Report', 0)

            for indicator in indicators:
                fg = None
                fig = None
                
                # EICV7 Indicators
                if indicator == 'Sex of the household heads by province, (EICV7)':
                    table = indicator_functions.EICV7_indicator_2_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Age profile of Household heads (%of each category), EICV7':
                    table = indicator_functions.EICV7_indicator_3_table(df)
                    fg, fig = indicator_functions.EICV7_indicator_3_figure(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Percentage of household in informal unions by urban/rural and Province, (EICV7)':
                    table = indicator_functions.EICV7_indicator_5_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Percentage of households in polygamous by area of residence and province, (EICV7)':
                    table = indicator_functions.EICV7_indicator_6_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Poverty levels by sex of the household head (EICV7)':
                    table = indicator_functions.EICV7_indicator_7_table(df)
                    fg, fig = indicator_functions.EICV7_indicator_7_figure(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Type of habitat by sex of the household head (EICV7)':
                    table = indicator_functions.EICV7_indicator_8_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Current occupancy status, by sex of the household head, (EICV7)':
                    table = indicator_functions.EICV7_indicator_9_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Main roofing material, by sex of the household head, (EICV7)':
                    table = indicator_functions.EICV7_indicator_10_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Main construction material of exterior wall by sex of the household head, (EICV7)':
                    table = indicator_functions.EICV7_indicator_11_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Main floor material, by sex of household head, (EICV7)':
                    table = indicator_functions.EICV7_indicator_12_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Main type of cooking fuel by sex of household head, (EICV7)':
                    table = indicator_functions.EICV7_indicator_13_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Main source of lighting by sex of household head, (EICV7)':
                    table = indicator_functions.EICV7_indicator_14_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Households with internet access at home, (EICV7)':
                    table = indicator_functions.EICV7_indicator_15_table(df)
                    fg, fig = indicator_functions.EICV7_indicator_15_figure(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Improved drinking water source, Unimproved & other drinking water sources by sex of household head (EICV7)':
                    table = indicator_functions.EICV7_indicator_16_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Households using improved sanitation, by type of sanitation used, by sex of household head, (EICV7)':
                    table = indicator_functions.EICV7_indicator_17_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Percentage distribution of household heads by employment status according to sex of household head (EICV7)':
                    table = indicator_functions.EICV7_indicator_18_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Workforce to population ratio by sex, age group and area of residence (EICV7)':
                    table = indicator_functions.EICV7_indicator_19_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Number of females per 100 males, by district, (EICV7)':
                    table = indicator_functions.EICV7_indicator_20_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Sex of the Household-heads by district, (EICV7)':
                    table = indicator_functions.EICV7_indicator_21_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Percentage of Households in informal Unions, by district (EICV7)':
                    table = indicator_functions.EICV7_indicator_22_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Percentage of population with health insurance, by district, (EICV7)':
                    table = indicator_functions.EICV7_indicator_23_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Distribution of workers by main occupation according to sex (EICV7)':
                    table = indicator_functions.EICV7_indicator_28_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Percentage distribution of working population by status in employment according to area of residence and sex (EICV7)':
                    table = indicator_functions.EICV7_indicator_29_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Percentage distribution of working population by institutional sector according to sex and type of residence (EICV7)':
                    table = indicator_functions.EICV7_indicator_30_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Distribution of workers by broad economic activity, according to level of education attained and sex (EICV7)':
                    table = indicator_functions.EICV7_indicator_31_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Mean working hours per week by consumption quintiles and broad sector of economic activity and sex (EICV7)':
                    table = indicator_functions.EICV7_indicator_32_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Percentage of population with health insurance by sex, (EICV7)':
                    table = indicator_functions.EICV7_indicator_33_table(df)
                    fg, fig = indicator_functions.EICV7_indicator_33_figure(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Gender Parity Index (GPI) for primary and secondary school attendance for girls compared to boys by urban/rural, province, age groups and consumption quintile, (EICV7)':
                    table = indicator_functions.EICV7_indicator_35_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Percentage of population aged 18 to 30 years who have ever attended tertiary education by sex, (EICV7)':
                    table = indicator_functions.EICV7_indicator_36_table(df)
                    fg, fig = indicator_functions.EICV7_indicator_36_figure(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Percentage of individuals (6+) that have ever attended school by sex and District, (EICV7)':
                    table = indicator_functions.EICV7_indicator_37_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Population aged 5 years and above with disability, by sex, (EICV7)':
                    table = indicator_functions.EICV7_indicator_38_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Percentage of population with health insurance by sex, (EICV7)':
                    table = indicator_functions.EICV7_indicator_39_table(df)
                    fg, fig = indicator_functions.EICV7_indicator_39_figure(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Percentage of population with health insurance, by type of insurance and by sex, (EICV7)':
                    table = indicator_functions.EICV7_indicator_40_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Net and gross attendance rates in primary school by urban/rural, province, and consumption quintile, (EICV7)':
                    table = indicator_functions.EICV7_indicator_41_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Distribution of population aged 3 and above by level of education attended by area of residence and sex (EICV7)':
                    table = indicator_functions.EICV7_indicator_42_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Net and Gross Attendance Rate in secondary school, by District, (EICV7)':
                    table = indicator_functions.EICV7_indicator_43_table(df)
                    interpretation = intepretor.interpret(table)

                # elif indicator == 'Ownership of household ICT tools by sex of household head (EICV7)':
                #     table = indicator_functions.EICV7_indicator_44_table(df)
                #     interpretation = intepretor.interpret(table)

                elif indicator == 'Literacy rate (%) of population aged 15 and above, according to urban/rural, province, consumption quintile and sex, (EICV7)':
                    table = indicator_functions.EICV7_indicator_45_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Computer literacy rate (%) of population aged 15 and above, according to urban/rural, province, consumption quintile and sex, (EICV7)':
                    table = indicator_functions.EICV7_indicator_46_table(df)
                    interpretation = intepretor.interpret(table)


                else:
                    continue

                # Add to HTML results
                img_base64 = None
                if fg:
                    buffer = BytesIO()
                    fg.savefig(buffer, format='png')
                    buffer.seek(0)
                    img_base64 = base64.b64encode(buffer.read()).decode('utf-8')
                    buffer.seek(0)  # Reset to insert into docx
                    img_stream = BytesIO(buffer.read())
                    buffer.close()
                    plt.close(fg)
                else:
                    img_stream = None

                results.append({
                        'indicator': indicator,
                        'table_html': table.to_html(classes="table-auto border", index=False, justify="left"),
                        'img_base64': img_base64,
                        'interpretation': interpretation
                    })


                
                # Add to Word document
                document.add_heading(indicator.replace('_', ' ').title(), level=1)

                 # Add image if available
                if img_stream:
                    document.add_picture(img_stream, width=Inches(6))
                    document.add_paragraph()  # space

                # Add table
                doc_table = document.add_table(rows=1, cols=len(table.columns))
                doc_table.style = 'Table Grid'
                hdr_cells = doc_table.rows[0].cells
                for i, col in enumerate(table.columns):
                    hdr_cells[i].text = str(col)

                for index, row in table.iterrows():
                    row_cells = doc_table.add_row().cells
                    for i, item in enumerate(row):
                        row_cells[i].text = str(item)

                document.add_paragraph()  # space

               
                if interpretation:
                    document.add_paragraph("Interpretation:", style='Heading 2')
                    document.add_paragraph(interpretation)

            # Save report to memory
            report_stream = BytesIO()
            document.save(report_stream)
            report_stream.seek(0)

            # Save report to disk (optional)
            file_to_save = dataset.split('/')[-1]
            report_filename = f"report_{file_to_save.split('.')[0]}.docx"
            report_path = os.path.join(UPLOAD_DIR, report_filename)
            with open(report_path, 'wb') as f:
                f.write(report_stream.getbuffer())

            # Render results in HTML
            return render(request, 'GDL_Full/generate_report.html', {
                'uploaded_files': os.listdir(UPLOAD_DIR),
                'selected_dataset': dataset,
                'results': results,
                'report_filename': report_filename,
                'show_download': True,
                'all_indicators': True,
                'generate_report': True,
                'surveys': surveys,
                
            })
        

        # Changed elif survey == 'LFS' or survey == 'lfs': to elif 'lfs' in survey.survey_name.strip().lower():
        elif survey_name.strip() == 'lfs':
            indicators = [
            'lfs_rate',
            'lfs_age_group',
            'Vulnerable employment as a percentage of total employment , by sex',
            'Unemployment rate by sex (in %) and by Age-group',
            'Distribution of the labour force participation rate by education attainment and sex (in %)',
            'Labour Force participation rate 16-24,by sex and by residence',
            'Employment to population ratio by sex and areas of residence (in %)',
            'Employment to population ratio by attained level of education and sex (in %)',
            'Distribution of Employed Population by Status in Employment and Sex (in %)',
            'Distribution of employed population by status in employment, according to sex (in %)',
            'Average monthly income (in Frws) from main employment by area of residence and sex',
            'Unemployment rate by attained level of education and sex among youth aged 16-30 years old (in %)',
            'Trend of labour force participation rate by area of residence and sex (in %)',
            'Trend of labour force participation rate by age groups and sex (in %)',
            'Distribution of employed population by institutional sector, according to sex (in %)',
            'Distribution of employed population by economic activity, according to sex (in %)',
            'Employment rate in formal by sex and by residence',
            'Employment rate in informal by sex and by residence',
            'Average monthly income (in Frws) from main employment by attained level of education and sex',
            'Average monthly income (in Frws) from main employment by age group and sex',
            'Labour force participation rate among person with disability and sex (in %)',
            'Employment to population ratio among person with disability and sex (in %)',
            'Unemployment rate among person with disabilities (in %)',
            'Share of females and males in employment according to institutional sector (in %)',
            'Average weekly actual hours spent in employment by sex (in number)',
            'Average weekly hours actually spent in employment by sex and institutional sector (in number)',
            'Unemployment rate by age group and sex (in %)',
            'Distribution of employed population by economic activity, area of residence, according to sex (in %)',
            'Mean monthly cash income (in Frws) from employment of employees at main job by Quintiles and sex',
            'Size distribution of income from employment by urban/rural area and sex (in %)',
            'Average weekly hours actually spent in employment by sex and area of residence (in number)',
            'Average weekly hours spent in employment by sex and level of education attained (in number)',
            'Distribution of employed population by status in employment, according to sex (in %)',
            'Average monthly income (in Frws) from main employment by area of residence and sex'
 
            ]
            results = []
            document = Document()
            document.add_heading('All Indicator Report', 0)

            for indicator in indicators:
                fg = None
                fig = None

                if indicator == 'Vulnerable employment as a percentage of total employment , by sex':
                    table = indicator_functions.lfs_indicator_1_table(df)
                    fg, fig = indicator_functions.lfs_indicator_1_figure(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Unemployment rate by sex (in %) and by Age-group':
                    table = indicator_functions.lfs_indicator_1_table(df)
                    # fg, fig = indicator_functions.lfs_indicator_2_figure(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Distribution of the labour force participation rate by area of residence and sex (in %)':
                    table = indicator_functions.lfs_indicator_3_table(df)
                    fg, fig = indicator_functions.lfs_indicator_3_figure(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Distribution of the labour force participation rate by age groups and sex (in %)':
                    table = indicator_functions.lfs_indicator_4_table(df)
                    fg, fig = indicator_functions.lfs_indicator_4_figure(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Distribution of the labour force participation rate by education attainment and sex (in %)':
                    table = indicator_functions.lfs_indicator_5_table(df)
                    fg, fig = indicator_functions.lfs_indicator_5_figure(df)
                    # print('========================== gpt =========================')
                    # print(intepretor.interpret(table))
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Labour Force participation rate 16-24,by sex and by residence':
                    table = indicator_functions.lfs_indicator_6_table(df)
                    fg, fig = indicator_functions.lfs_indicator_6_figure(df)
                    # print('========================== gpt =========================')
                    # print(intepretor.interpret(table))
                    interpretation = intepretor.interpret(table)


                elif indicator == 'Employment to population ratio by sex and areas of residence (in %)':
                    table = indicator_functions.lfs_indicator_7_table(df)
                    fg, fig = indicator_functions.lfs_indicator_7_figure(df)
                    # print('========================== gpt =========================')
                    # print(intepretor.interpret(table))
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Unemployment rate by attained level of education and sex among youth aged 16-30 years old (in %)':
                    table = indicator_functions.lfs_indicator_21_table(df)
                    # fg, fig = indicator_functions.lfs_indicator_7_figure(df)
                elif indicator == 'Employment to population ratio by attained level of education and sex (in %)':
                    table = indicator_functions.lfs_indicator_8_table(df)
                    fg, fig = indicator_functions.lfs_indicator_8_figure(df)
                    # print('========================== gpt =========================')
                    # print(intepretor.interpret(table))
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Average monthly income (in Frws) from main employment by area of residence and sex':
                    table = indicator_functions.lfs_indicator_16_table(df)
                    # fg, fig = indicator_functions.lfs_indicator_7_figure(df)
                elif indicator == 'Distribution of employed population by status in employment, according to sex (in %)':
                    table = indicator_functions.lfs_indicator_9_table(df)
                    fg, fig = indicator_functions.lfs_indicator_9_figure(df)
                    # print('========================== gpt =========================')
                    # print(intepretor.interpret(table))
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Trend of labour force participation rate by area of residence and sex (in %)':
                    table = indicator_functions.lfs_indicator_23_table(df)
                    # fg, fig = indicator_functions.lfs_indicator_7_figure(df)
                elif indicator == 'Distribution of employed population by institutional sector, according to sex (in %)':
                    table = indicator_functions.lfs_indicator_10_table(df)
                    fg, fig = indicator_functions.lfs_indicator_10_figure(df)
                    # print('========================== gpt =========================')
                    # print(intepretor.interpret(table))
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Trend of labour force participation rate by age groups and sex (in %)':
                    table = indicator_functions.lfs_indicator_24_table(df)
                    # fg, fig = indicator_functions.lfs_indicator_7_figure(df)
                elif indicator == 'Share of females and males in employment according to institutional sector (in %)':
                    table = indicator_functions.lfs_indicator_11_table(df)
                    fg, fig = indicator_functions.lfs_indicator_11_figure(df)
                    # print('========================== gpt =========================')
                    # print(intepretor.interpret(table))
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Trend of labour force participation rate by age groups and sex (in %)':
                    table = indicator_functions.lfs_indicator_26_table(df)
                    # fg, fig = indicator_functions.lfs_indicator_7_figure(df)
                elif indicator == 'Distribution of employed population by economic activity, according to sex (in %)':
                    table = indicator_functions.lfs_indicator_12_table(df)
                    fg, fig = indicator_functions.lfs_indicator_12_figure(df)
                    # print('========================== gpt =========================')
                    # print(intepretor.interpret(table))
                    interpretation = intepretor.interpret(table)

                    
                elif indicator == 'Employment rate in formal by sex and by residence':
                    table = indicator_functions.lfs_indicator_13_table(df)
                    fg, fig = indicator_functions.lfs_indicator_13_figure(df)
                    # print('========================== gpt =========================')
                    # print(intepretor.interpret(table))
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Employment rate in informal by sex and by residence':
                    table = indicator_functions.lfs_indicator_14_table(df)
                    fg, fig = indicator_functions.lfs_indicator_14_figure(df)
                    # print('========================== gpt =========================')
                    # print(intepretor.interpret(table))
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Average monthly income (in Frws) from main employment by attained level of education and sex':
                    table = indicator_functions.lfs_indicator_15_table(df)
                    fg, fig = indicator_functions.lfs_indicator_15_figure(df)
                    # print('========================== gpt =========================')
                    # print(intepretor.interpret(table))
                    interpretation = intepretor.interpret(table)



                elif indicator == 'Average monthly income (in Frws) from main employment by age group and sex':
                    table = indicator_functions.lfs_indicator_17_table(df)
                    fg, fig = indicator_functions.lfs_indicator_17_figure(df)
                    # print('========================== gpt =========================')
                    # print(intepretor.interpret(table))
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Labour force participation rate among person with disability and sex (in %)':
                    table = indicator_functions.lfs_indicator_18_table(df)
                    # print('========================== gpt =========================')
                    # print(intepretor.interpret(table))
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Employment to population ratio among person with disability and sex (in %)':
                    table = indicator_functions.lfs_indicator_19_table(df)
                    # print('========================== gpt =========================')
                    # print(intepretor.interpret(table))
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Unemployment rate among person with disabilities (in %)':
                    table = indicator_functions.lfs_indicator_20_table(df)
                    # print('========================== gpt =========================')
                    # print(intepretor.interpret(table))
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Share of females and males in employment according to institutional sector (in %)':
                    table = indicator_functions.lfs_indicator_25_table(df)
                    fg, fig = indicator_functions.lfs_indicator_25_figure(df)
                    # print('========================== gpt =========================')
                    # print(intepretor.interpret(table))
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Average weekly actual hours spent in employment by sex (in number)':
                    table = indicator_functions.lfs_indicator_27_table(df)
                    # fg, fig = indicator_functions.lfs_indicator_27_figure(df)
                    # print('========================== gpt =========================')
                    # print(intepretor.interpret(table))
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Average weekly hours actually spent in employment by sex and institutional sector (in number)':
                    table = indicator_functions.lfs_indicator_30_table(df)
                    # fg, fig = indicator_functions.lfs_indicator_30_figure(df)
                    # print('========================== gpt =========================')
                    # print(intepretor.interpret(table))
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Unemployment rate by age group and sex (in %)':
                    table = indicator_functions.lfs_indicator_31_table(df)
                    # fg, fig = indicator_functions.lfs_indicator_30_figure(df)
                    # print('========================== gpt =========================')
                    # print(intepretor.interpret(table))
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Distribution of employed population by economic activity, area of residence, according to sex (in %)':
                    table = indicator_functions.lfs_indicator_32_table(df)
                    # fg, fig = indicator_functions.lfs_indicator_30_figure(df)
                    # print('========================== gpt =========================')
                    # print(intepretor.interpret(table))
                    interpretation = intepretor.interpret(table)
                elif indicator == 'Mean monthly cash income (in Frws) from employment of employees at main job by Quintiles and sex':
                    table = indicator_functions.lfs_indicator_34_table(df)
                    # fg, fig = indicator_functions.lfs_indicator_30_figure(df)
                    # print('========================== gpt =========================')
                    # print(intepretor.interpret(table))
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Size distribution of income from employment by urban/rural area and sex (in %)':
                    table = indicator_functions.lfs_indicator_35_table(df)
                    interpretation = intepretor.interpret(table)

                    
                elif indicator == 'Average weekly hours actually spent in employment by sex and area of residence (in number)':
                    table = indicator_functions.lfs_indicator_39_table(df)
                    fg, fig = indicator_functions.lfs_indicator_39_figure(df)
                    # print('========================== gpt =========================')
                    # print(intepretor.interpret(table))
                    interpretation = intepretor.interpret(table)
                
                elif indicator == 'Average weekly hours spent in employment by sex and level of education attained (in number)':
                    table = indicator_functions.lfs_indicator_40_table(df)
                    # fg, fig = indicator_functions.lfs_indicator_40_figure(df)
                    # print('========================== gpt =========================')
                    # print(intepretor.interpret(table))
                    interpretation = intepretor.interpret(table)

              
                elif indicator == 'Distribution of employed population by status in employment, according to sex (in %)':
                    table = indicator_functions.lfs_indicator_42_table(df)
                    # fg, fig = indicator_functions.lfs_indicator_42_figure(df)
                    # print('========================== gpt =========================')
                    # print(intepretor.interpret(table))
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Average monthly income (in Frws) from main employment by area of residence and sex':
                    table = indicator_functions.lfs_indicator_43_table(df)
                    # fg, fig = indicator_functions.lfs_indicator_42_figure(df)
                    # print('========================== gpt =========================')
                    # print(intepretor.interpret(table))
                    interpretation = intepretor.interpret(table)    

                else:
                    continue

                # Add to HTML results
                img_base64 = None
                if fg:
                    buffer = BytesIO()
                    fg.savefig(buffer, format='png')
                    buffer.seek(0)
                    img_base64 = base64.b64encode(buffer.read()).decode('utf-8')
                    buffer.seek(0)  # Reset to insert into docx
                    img_stream = BytesIO(buffer.read())
                    buffer.close()
                    plt.close(fg)
                else:
                    img_stream = None
                

                results.append({
                    'indicator': indicator,
                    'table_html': table.to_html(classes="table-auto border", index=False),
                    'img_base64': img_base64,
                    'interpretation':interpretation
                })


                # Add to Word document
                document.add_heading(indicator.replace('_', ' ').title(), level=1)

                # Add image if available
                if img_stream:
                    document.add_picture(img_stream, width=Inches(6))
                    document.add_paragraph()  # space

                # Add table
                doc_table = document.add_table(rows=1, cols=len(table.columns))
                doc_table.style = 'Table Grid'
                hdr_cells = doc_table.rows[0].cells
                for i, col in enumerate(table.columns):
                    hdr_cells[i].text = str(col)

                for index, row in table.iterrows():
                    row_cells = doc_table.add_row().cells
                    for i, item in enumerate(row):
                        row_cells[i].text = str(item)

                if interpretation:
                    document.add_paragraph("Interpretation:", style='Heading 2')
                    document.add_paragraph(interpretation)

                

            # Save report to memory
            report_stream = BytesIO()
            document.save(report_stream)
            report_stream.seek(0)

            # Save report to disk (optional)
            file_to_save = dataset.split('/')[-1]
            report_filename = f"report_{file_to_save.split('.')[0]}.docx"
            report_path = os.path.join(UPLOAD_DIR, report_filename)
            with open(report_path, 'wb') as f:
                f.write(report_stream.getbuffer())

            # Render results in HTML
            return render(request, 'GDL_Full/generate_report.html', {
                'uploaded_files': os.listdir(UPLOAD_DIR),
                'selected_dataset': dataset,
                'results': results,
                'report_filename': report_filename,
                'show_download': True,
                'all_indicators': True,
                'generate_report': True,
                'surveys': surveys,  # ✅ for initial page load or after error
            })
        

        elif survey_name.strip() == 'est_census':
            indicators = [
            'Distribution of enterprises by size and by sex of manager',
            'Distribution of establishments (Number and %) by economic activity by sex of the manager',
            'Distribution of Establishment in Private and mixed sector by Legal status by sex of the manager',
            'Distribution of establishments’ workers by district and by sex', 'Distribution of workers by district and sex',
            'Distribution of workers by economic activities and by sex',
            'Distribution of workers (counts and percentages) by sex and by economic activities',
            'Number of Employees by sex and by institutional sector',
            'Number of Employees by Establishment’s year of starting operation and by sex'
            ]

            results = []
            document = Document()
            document.add_heading('All Indicator Report', 0)

            for indicator in indicators:
                fg = None
                fig = None

                if indicator == 'Distribution of enterprises by size and by sex of manager':
                    table = indicator_functions.est_census_indicator_2_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Distribution of establishments (Number and %) by economic activity by sex of the manager':
                    table = indicator_functions.est_census_indicator_3_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Distribution of Establishment in Private and mixed sector by Legal status by sex of the manager':
                    table = indicator_functions.est_census_indicator_5_table(df)
                    fg, fig = indicator_functions.est_census_indicator_5_figure(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Distribution of establishments’ workers by district and by sex':
                    table = indicator_functions.est_census_indicator_7_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Distribution of workers by district and sex':
                    table = indicator_functions.est_census_indicator_8_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Distribution of workers by economic activities and by sex':
                    table = indicator_functions.est_census_indicator_9_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Distribution of workers (counts and percentages) by sex and by economic activities':
                    table = indicator_functions.est_census_indicator_10_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Number of Employees by sex and by institutional sector':
                    table = indicator_functions.est_census_indicator_11_table(df)
                    interpretation = intepretor.interpret(table)

                elif indicator == 'Number of Employees by Establishment’s year of starting operation and by sex':
                    table = indicator_functions.est_census_indicator_12_table(df)
                    interpretation = intepretor.interpret(table)



                
                

                else:
                    continue

                # Add to HTML results
                img_base64 = None
                if fg:
                    buffer = BytesIO()
                    fg.savefig(buffer, format='png')
                    buffer.seek(0)
                    img_base64 = base64.b64encode(buffer.read()).decode('utf-8')
                    buffer.seek(0)  # Reset to insert into docx
                    img_stream = BytesIO(buffer.read())
                    buffer.close()
                    plt.close(fg)
                else:
                    img_stream = None
                

                results.append({
                    'indicator': indicator,
                    'table_html': table.to_html(classes="table-auto border", index=False),
                    'img_base64': img_base64,
                    'interpretation':interpretation
                })


                # Add to Word document
                document.add_heading(indicator.replace('_', ' ').title(), level=1)

                # Add image if available
                if img_stream:
                    document.add_picture(img_stream, width=Inches(6))
                    document.add_paragraph()  # space

                # Add table
                doc_table = document.add_table(rows=1, cols=len(table.columns))
                doc_table.style = 'Table Grid'
                hdr_cells = doc_table.rows[0].cells
                for i, col in enumerate(table.columns):
                    hdr_cells[i].text = str(col)

                for index, row in table.iterrows():
                    row_cells = doc_table.add_row().cells
                    for i, item in enumerate(row):
                        row_cells[i].text = str(item)

                if interpretation:
                    document.add_paragraph("Interpretation:", style='Heading 2')
                    document.add_paragraph(interpretation)

                

            # Save report to memory
            report_stream = BytesIO()
            document.save(report_stream)
            report_stream.seek(0)

            # Save report to disk (optional)
            file_to_save = dataset.split('/')[-1]
            report_filename = f"report_{file_to_save.split('.')[0]}.docx"
            report_path = os.path.join(UPLOAD_DIR, report_filename)
            with open(report_path, 'wb') as f:
                f.write(report_stream.getbuffer())

            # Render results in HTML
            return render(request, 'GDL_Full/generate_report.html', {
                'uploaded_files': os.listdir(UPLOAD_DIR),
                'selected_dataset': dataset,
                'results': results,
                'report_filename': report_filename,
                'show_download': True,
                'all_indicators': True,
                'generate_report': True
            })
        
    # changed analyst-report to analyst_reports so as analyst_report to be as it is in the url
    return redirect('analyst_report')

# ====================== download report =====================
def download_report(request, filename):
    file_path = os.path.join(UPLOAD_DIR, filename)
    if os.path.exists(file_path):
        return FileResponse(open(file_path, 'rb'), as_attachment=True, filename=filename)
    else:
        return HttpResponse("File not found", status=404)

#===================AI ANALYTICS============================


# Load vector DB
vector_db = pd.read_pickle(vars.paths())  # Adjust path as needed


# Set your API key
openai.api_key = vars.key()

# ============================================================================================================================
# The system which uses the tool_calls inside the llm
# ============================================================================================================================

# Global conversation memory
convo_df = pd.DataFrame(columns=[
    'user', 'assistant', 'embedding',
    'prompt_tokens', 'completion_tokens', 'total_tokens'
])


# -------------------------
# AI Analytics Page
# -------------------------
def ai_analytics(request):
    """Render AI analytics page"""
    print("[DEBUG] Rendering AI analytics page...")
    return render(request, "GDL_Full/ai_analytics.html")


# -------------------------
# Chat Endpoint
# -------------------------
@csrf_exempt
def chat(request):
    global convo_df

    if request.method != "POST":
        return JsonResponse({"error": "POST request required"}, status=400)

    data = json.loads(request.body)
    user_input = data.get("message", "").strip()
    if not user_input:
        return JsonResponse({"error": "Empty input"}, status=400)

    try:
        # ✅ Wrap the backend logic so errors don't break the UI
        assistant_reply, convo_df = chat_with_tools(user_input, convo_df, vector_db)

        # Save conversation history after each interaction
        convo_df.to_pickle("conversation_log.pkl")

        response_data = {
            "reply": assistant_reply,
            "timestamp": datetime.now().strftime("%H:%M")
        }
        return JsonResponse(response_data)

    except Exception as e:
        # ✅ Return a JSON error instead of crashing
        print("❌ Chat backend error:", str(e))
        return JsonResponse(
            {"error": "Something went wrong. Please try again."},
            status=500
        )

# chatbot user feedback gathering 
@csrf_exempt
@csrf_exempt
def chatusefeedback(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            session_id = data.get("session_id")
            rating_type = data.get("rating_type")  # "like", "dislike", or None
            ai_message_text = data.get("ai_message_text")

            if not session_id or not ai_message_text:
                return JsonResponse({"status": "error", "message": "Missing session or AI message"}, status=400)

            if rating_type:  # Like or Dislike -> create/update
                obj, _ = Chatbot_User_Feedback.objects.update_or_create(
                    session_id=session_id,
                    ai_message_text=ai_message_text,
                    defaults={
                        "rating_type": rating_type,
                        "feedback_choices": data.get("feedback", []),
                        "comment": data.get("comment", ""),
                        "user_agent": request.META.get("HTTP_USER_AGENT", ""),
                        "ip_address": request.META.get("REMOTE_ADDR", ""),
                    }
                )
                return JsonResponse({"status": "success", "action": "saved"})
            else:  # rating_type is None -> delete record if exists
                deleted, _ = Chatbot_User_Feedback.objects.filter(
                    session_id=session_id,
                    ai_message_text=ai_message_text
                ).delete()
                return JsonResponse({"status": "success", "action": "deleted", "deleted_count": deleted})

        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=400)

    return JsonResponse({"status": "method_not_allowed"}, status=405)


# ============================================================================================================================
# The system which uses the tool_calls inside the llm
# ============================================================================================================================


#======================== analyst login view===========================================

def custom_login(request):
    error = None

    if request.method == 'POST':
        identifier = request.POST.get('identifier')
        password = request.POST.get('password')

        try:
            user_obj = User.objects.get(username=identifier)
        except User.DoesNotExist:
            try:
                user_obj = User.objects.get(email=identifier)
            except User.DoesNotExist:
                user_obj = None

        if user_obj:
            user = authenticate(username=user_obj.username, password=password)
            if user is not None and not user.is_superuser:
                login(request, user)
                return redirect('analyst_report')  # Replace with your target URL name
            else:
                error = "Invalid credentials or unauthorized access."
        else:
            error = "User not found."

    return render(request, 'GDL_Full/analyst_login.html', {'error': error})

#======================working on session killing==================================
# views.py
def analyst_logout(request):
    request.session.flush()  # Removes all session data
    return redirect('custom_login')


#===============Analyst all indicators and generate report for all=================

# views.py
@login_required
def analyst_report(request):
   surveys = Survey.objects.all()
   return render(request, 'GDL_Full/generate_report.html', {'surveys': surveys})

@login_required
def get_indicators(request, survey_id):
    try:
        files = Survey.objects.get(survey_id=survey_id)
        # print(f'====== dataset ====== {files.file.name}')
        file_name = os.path.basename(files.file.name)
        fl = [{'name': file_name}]
        return JsonResponse({'indicators': fl})
    except Survey.DoesNotExist:
        return JsonResponse({'indicators': []})


# ====================================== viz view ===================================
def chart_view(request):
    # Your actual dataframe here
    Survey = 'eicv7'
    data  = pd.read_stata(vars.lsf_2024())
    eicv4 = pd.read_stata(vars.eicv4())
    eicv5 = pd.read_stata(vars.eicv5())
    eicv7 = pd.read_stata(vars.eicv7())
    isic = plot_distribution_by_isic_high_level_top10(data)
    formal = analyze_formal_employment(data)
    emp_ratio = plot_epr_separately(data) 
    lfs_dist_ag_sex = indicator_functions.lfs_indicator_4_table(data)
    lfs_edu_sex = indicator_functions.lfs_indicator_5_table(data)
    lfs_16_24 = indicator_functions.lfs_indicator_6_table(data)

    pop_struct = indicator_functions.population_structure_by_sex_five_year_group(eicv7)
    females_males = indicator_functions.females_per_100_males(eicv7,Survey)
    hh_heads = indicator_functions.sex_of_household_heads_tbl(eicv7,Survey)
    pop_struct = pop_struct.iloc[1:]
    females_males = females_males.iloc[1:, :6]
    hh_heads = hh_heads.iloc[3:, :4]

    chart_data = {
        'labels': isic.index.tolist(),
        'male': isic['Male'].tolist(),
        'female': isic['Female'].tolist(),
        'title':'Distribution of employed population by economic activity, according to sex (in %)'
    }
    
    # Second chart (Formal)
    formal_data = {
        'labels': formal.index.tolist(),
        'male': formal['Male'].tolist(),
        'female': formal['Female'].tolist(),
        'title':'Employment rate in formal  by sex and by residence(%)'
    }

    emp_ration_data = {
        'labels': emp_ratio['attained'].tolist(),
        'male': emp_ratio['Male'].tolist(),
        'female': emp_ratio['Female'].tolist(),
        'title':'Employment-to-Population Ratio Trend by Education and Sex (%)'
    }

    pop_struct_data = {
        'labels': pop_struct['index'].tolist(),
        'male': pop_struct['Male (%)'].tolist(),
        'female': pop_struct['Female (%)'].tolist(),
        'title':'Population Pyramid by sex and five-year age group'
    }
   
    if 'Kigali City' in females_males.columns:            
            females_males_data = {
                'labels': females_males['age_group'].tolist(),
                'kigali': females_males['Kigali City'].tolist(),
                'southern': females_males['Southern Province'].tolist(),
                'western': females_males['Western Province'].tolist(),
                'northern': females_males['Northern Province'].tolist(),
                'eastern': females_males['Eastern Province'].tolist(),
                'title':'Number of females per 100 males, by province and age group'
            }  
    elif 'City of Kigali' in females_males.columns:
            
            females_males_data = {
                'labels': females_males['age_group'].tolist(),
                'kigali': females_males['City of Kigali'].tolist(),
                'southern': females_males['Southern'].tolist(),
                'western': females_males['Western'].tolist(),
                'northern': females_males['Northern'].tolist(),
                'eastern': females_males['Eastern'].tolist(),
                'title':'Number of females per 100 males, by province and age group'
            } 
    
    hh_heads_data = {
        'labels': hh_heads['EICV5'].tolist(),
        'male_head': hh_heads['Male-headed'].tolist(),
        'female_head': hh_heads['Female-headed'].tolist(),
        'defacto': hh_heads['De facto Female-headed'].tolist(),
        'title':'Sex of the household heads by province'
    }


    # Distribution of the labour force participation rate by age groups and sex (in %) 
    lfs_dist_ag_sex_data = {
        'labels': lfs_dist_ag_sex['Age Group'].tolist(),
        'male': lfs_dist_ag_sex['Male'].tolist(),
        'female': lfs_dist_ag_sex['Female'].tolist(),
        'title':'Distribution of the labour force participation rate by age groups and sex (in %)'
    }

    # Distribution of the labour force participation rate by education attainment and sex (in %)

    lfs_edu_sex_data = {
        'labels': lfs_edu_sex.T.iloc[1:,:].index.tolist(),
        'male': lfs_edu_sex.T.iloc[1:,:][0].tolist(),
        'female': lfs_edu_sex.T.iloc[1:,:][1].tolist(),
        'title':'Distribution of the labour force participation rate by education attainment and sex (in %)'
        
    }

    # Labour Force participation rate 16-24,by sex and by residence ['Province', 'Male', 'Female']
    lfs_16_24_data = {
        'labels': lfs_16_24['Province'].tolist(),
        'male': lfs_16_24['Male'].tolist(),
        'female': lfs_16_24['Female'].tolist(),
        'title':'Labour Force participation rate 16-24,by sex and by residence'
        
    }



    return render(request, 'GDL_Full/visualisation.html', {
        'chart_data': chart_data,
        'formal_data': formal_data,
        'emp_ratio':emp_ration_data,
        'pyramid_data':pop_struct_data,
        'females_males_data':females_males_data,
        'hh_heads_data':hh_heads_data,
        'lfs_dist_ag_sex':lfs_dist_ag_sex_data,
        'lfs_edu_sex':lfs_edu_sex_data,
        'lfs_16_24':lfs_16_24_data,
    })
    
    # ====================================== all indicators interfcace ======================

def selected_indicator(request, indicator_id):
    
    survey = get_object_or_404(Indicator, pk=indicator_id)
    sel_survey = survey.survey
    # survey_phase = surve
    survey_name = survey.survey
    survey_name = survey_name.__str__().split()[0]
    # selected_filter = ''
    if(survey_name == 'lfs'):
        selected_filter = request.GET.get('filter', 'LFS_2024') 
    elif survey_name =='eicv':
        selected_filter = request.GET.get('filter', 'eicv7') 

    if selected_filter == 'LFS_2022':
        data = pd.read_stata(vars.lsf_2022())
        # print('============================================ am default =========================================')
        # print(f'================================ survey: {survey_name.__str__().split()[0]} ================================')
    elif selected_filter == 'LFS_2023':
        data = pd.read_stata(vars.lsf_2023())
    elif selected_filter == 'LFS_2024':
        data = pd.read_stata(vars.lsf_2024())
    elif selected_filter == 'eicv4':
        data = pd.read_stata(vars.eicv4())
        print('================================================ eicv 4==============================================')
        print(f'================================ survey: {selected_filter} ================================')
       
    elif selected_filter == 'eicv5':
        data = pd.read_stata(vars.eicv5())
        print('================================================ eicv 5==============================================')
        print(f'================================ survey: {selected_filter} ================================')
    elif selected_filter == 'eicv7':
        data = pd.read_stata(vars.eicv7())
        print('================================================ eicv 7==============================================')
        print(f'================================ survey: {selected_filter} ================================')
        # print(data.columns)

    # data  = pd.read_stata(vars.lsf_2022())
    # eicv4 = pd.read_stata(vars.eicv4())
    # lfs2024 = pd.read_stata(vars.lsf_2024())
    indicator = get_object_or_404(Indicator, pk=indicator_id)
    indicator_name = indicator.indicator_name
    # Survey = indicator.survey.survey_name

    if(indicator_name == 'Population structure (%), by sex and five-year age group'):
        tabs  = {
            'map': 'Map',
            'bar': 'Bar',
            'line': 'Line',
        }

    elif(indicator_name == 'Distribution of the labour force participation rate by age groups and sex (in %)'):
        tbl = indicator_functions.lfs_indicator_4_table(data)
        # tbln = indicator_functions.generate_LFPR_table(data)
        # print(f' colus: {tbln.columns}')  ['Area of Residence', 'Male', 'Female']
        lfs_rate = {
                'labels': tbl['Age Group'].tolist(),
                'Male': tbl['Male'].tolist(),
                'Female': tbl['Female'].tolist(),
                'title':f'Distribution of the labour force participation rate by age groups and sex (in %) -{selected_filter}',


            }
        
        tabs  = {
            'bar': 'Bar',
            'line': 'Line', 
        }
        fliter  = {
            'LFS_2024': 'LFS 2024',
            'LFS_2023': 'LFS 2023',
            'LFS_2022': 'LFS 2022', 
        }
        intrepretations = intepretor.interpret_indicator(lfs_rate)
    elif(indicator_name == 'Distribution of the labour force participation rate by area of residence and sex (in %)'):
        # tbl = indicator_functions.LFPR_by_agegroup_sex(data)
        tbln = indicator_functions.lfs_indicator_3_table(data)
        # print(f' colus: {tbln.columns}')  ['Area of Residence', 'Male', 'Female']
        lfs_rate = {
                'labels': tbln['Area of Residence'].tolist(),
                'Male': tbln['Male'].tolist(),
                'Female': tbln['Female'].tolist(),
                'title':f'Distribution of labour force participation rate by area of residence and sex (in %) - {selected_filter}',

            }        
        tabs  = {
            'bar': 'Bar',
            'line': 'Line', 
        }
        fliter  = {
            'LFS_2024': 'LFS 2024',
            'LFS_2023': 'LFS 2023',
            'LFS_2022': 'LFS 2022', 
        }
        intrepretations = intepretor.interpret_indicator(lfs_rate)

    elif(indicator_name == 'Distribution of the labour force participation rate by education attainment and sex (in %)'):
        tbl = indicator_functions.lfs_indicator_5_table(data)
        print(f' colus: {tbl}') 
        lfs_rate = {
                'labels': tbl['Sex'].tolist(),
                'None': tbl['None'].tolist(),
                'Primary': tbl['Primary'].tolist(),
                'Lower_secondary': tbl['Lower secondary'].tolist(),
                'Upper_secondary': tbl['Upper secondary'].tolist(),
                'University': tbl['University'].tolist(),
                'title':f'Distribution of the labour force participation rate by education attainment and sex (in %) - {selected_filter}',

            }        
        tabs  = {
            'bar': 'Bar',
            # 'line': 'Line', 
        }
        fliter  = {
            'LFS_2024': 'LFS 2024',
            'LFS_2023': 'LFS 2023',
            'LFS_2022': 'LFS 2022', 
        }
        intrepretations = intepretor.interpret_indicator(lfs_rate)
    elif(indicator_name == 'Labour Force participation rate 16-24,by sex and by residence'):
        tbl = indicator_functions.lfs_indicator_6_table(data)
        # print(f' colus: {tbl}')  (['', '', '']
        lfs_rate = {
                'labels': tbl['Province'].tolist(),
                'Male': tbl['Male'].tolist(),
                'Female': tbl['Female'].tolist(),
                'title':f'Labour Force participation rate 16-24,by sex and by residence - {selected_filter}',

            }        
        tabs  = {
            'bar': 'Bar',
            'line': 'Line', 
        }
        fliter  = {
            'LFS_2024': 'LFS 2024',
            'LFS_2023': 'LFS 2023',
            'LFS_2022': 'LFS 2022', 
        }
        intrepretations = intepretor.interpret_indicator(lfs_rate)
       
    elif(indicator_name == 'Employment to population ratio by sex and areas of residence (in %)'):
        tbl = indicator_functions.lfs_indicator_7_table(data)
        # print(f' colus: {tbl.columns}')  ['Area of Residence', 'Male', 'Female']
        lfs_rate = {
                'labels': tbl['Area of Residence'].tolist(),
                'Male': tbl['Male'].tolist(),
                'Female': tbl['Female'].tolist(),
                'title':f'Employment to population ratio by sex and areas of residence (in %) - {selected_filter}',

            }        
        tabs  = {
            'bar': 'Bar',
            'line': 'Line', 
        }
        fliter  = {
            'LFS_2024': 'LFS 2024',
            'LFS_2023': 'LFS 2023',
            'LFS_2022': 'LFS 2022', 
        }
        intrepretations = intepretor.interpret_indicator(lfs_rate)
    elif(indicator_name == 'Employment to population ratio by attained level of education and sex (in %)'):
        tbl = indicator_functions.lfs_indicator_8_table(data)
        # print(f' colus: {tbl.columns}')  ['', 'Male', 'Female']
        lfs_rate = {
                'labels': tbl['attained'].tolist(),
                'Male': tbl['Male'].tolist(),
                'Female': tbl['Female'].tolist(),
                'title':f'Employment to population ratio by attained level of education and sex (in %) - {selected_filter}',

            }        
        tabs  = {
            'bar': 'Bar',
            'line': 'Line', 
        }
        fliter  = {
            'LFS_2024': 'LFS 2024',
            'LFS_2023': 'LFS 2023',
            'LFS_2022': 'LFS 2022', 
        }
        intrepretations = intepretor.interpret_indicator(lfs_rate)
    elif(indicator_name == 'Distribution of employed population by status in employment, according to sex (in %)'):
        tbl = indicator_functions.lfs_indicator_9_table(data)
        tbl = tbl.iloc[:5,:]
        lfs_rate = {
                'labels': tbl['Employment Status'].tolist(),
                'Male': tbl['Male (%)'].tolist(),
                'Female': tbl['Female (%)'].tolist(),
                # 'Total': tbl['Total (%)'].tolist(),
                'title':f'Distribution of employed population by status in employment, according to sex (in %) - {selected_filter}',

              }        
        tabs  = {
            'bar': 'Bar',
            'line': 'Line', 
        }
        fliter  = {
            'LFS_2024': 'LFS 2024',
            'LFS_2023': 'LFS 2023',
            'LFS_2022': 'LFS 2022', 
        }
        intrepretations = intepretor.interpret_indicator(lfs_rate)
    
    elif(indicator_name == 'Number of females per 100 males, by province and age group'):
        tbl = indicator_functions.females_per_100_males(data,selected_filter)
        print('=======================================================================================')
        print(f' colus: {tbl}') 
        kgl = ''
        lfs_rate = ''
        if 'Kigali City' in tbl.columns:
            lfs_rate = {
                'labels': tbl['age_group'].tolist(),
                'Kigali City': tbl['Kigali City'].tolist(),
                'Southern Province': tbl['Southern Province'].tolist(),
                'Western Province': tbl['Western Province'].tolist(),
                'Northern Province': tbl['Northern Province'].tolist(),
                'Eastern Province': tbl['Eastern Province'].tolist(),
                'title':f'Number of females per 100 males, by province and age group - {selected_filter}',

              }  
        elif 'City of Kigali' in tbl.columns:
            lfs_rate = {
                'labels': tbl['age_group'].tolist(),
                'Kigali City': tbl['City of Kigali'].tolist(),
                'Southern Province': tbl['Southern'].tolist(),
                'Western Province': tbl['Western'].tolist(),
                'Northern Province': tbl['Northern'].tolist(),
                'Eastern Province': tbl['Eastern'].tolist(),
                'title':f'Number of females per 100 males, by province and age group - {selected_filter}',

              } 
             
        tabs  = {
            'bar': 'Bar',
            'line': 'Line', 
        }
        fliter  = {
            'eicv7': 'EICV7',
            'eicv5': 'EICV5',
            'eicv4': 'EICV4',
        }
        intrepretations = intepretor.interpret_indicator(lfs_rate,)
        
    elif(indicator_name == 'Sex of the household heads by province'):
        tbl = indicator_functions.sex_of_household_heads_tbl(data,selected_filter)
        print('==========================================retrieved data=============================================')
        print(tbl)
        tbl = tbl.iloc[:8,:4]
        # print(f' colus: {tbl.iloc[:8,:4]}') 
        lfs_rate = {
                'labels': tbl['EICV5'].tolist(),
                'Male Headed': tbl['Male-headed'].tolist(),
                'Female Headed': tbl['Female-headed'].tolist(),
                'De facto Female Headed': tbl['De facto Female-headed'].tolist(),
                'title':f'Sex of the household heads by province - {selected_filter}',

              }        
        tabs  = {
            'bar': 'Bar',
            'line': 'Line', 
        }
        fliter  = {
            'eicv7': 'EICV7',
            'eicv5': 'EICV5',
            'eicv4': 'EICV4',
        }
        intrepretations = intepretor.interpret_indicator(lfs_rate)
    
    return render(request, "GDL_Full/indicator.html",
                  {
                      'indicator_id': indicator_id,
                      'tabs':tabs,
                      'lfs_rate':lfs_rate,
                      'fliter':fliter,
                      'selected_filter': selected_filter,
                      'intrepretations':intrepretations
                      })
#   sex_of_household_heads_tbl 

# contact us page
def contact_us(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your message has been sent successfully!')
            return redirect('contact_us')  # refresh page after submission
    else:
        form = ContactForm()

    return render(request, 'GDL_Full/contact.html', {'form': form})
        

