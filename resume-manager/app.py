# 简历管理系统 MVP
# 后端开发专用版

from flask import Flask, render_template, request, redirect, url_for, jsonify
from datetime import datetime
import sqlite3
import json
import re
import os
from collections import Counter

app = Flask(__name__)

# 数据库初始化
def init_db():
    conn = sqlite3.connect('resume.db')
    c = conn.cursor()

    # 公司履历表（工作经历）
    c.execute('''
        CREATE TABLE IF NOT EXISTS companies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            position TEXT NOT NULL,
            period TEXT,
            location TEXT,
            summary TEXT,        -- 总体职责概述
            highlights TEXT,     -- JSON数组，工作亮点
            tech_stack TEXT,     -- JSON数组，使用技术栈
            is_current INTEGER DEFAULT 0,  -- 是否当前公司
            sort_order INTEGER DEFAULT 0,  -- 排序（倒序）
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 项目经历表
    c.execute('''
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_id INTEGER,
            title TEXT NOT NULL,
            company TEXT,       -- 冗余字段，兼容旧数据
            period TEXT,
            description TEXT,
            tech_stack TEXT,    -- JSON数组
            highlights TEXT,    -- JSON数组，每个元素包含content和tags
            metrics TEXT,
            difficulty TEXT,    -- 简单/中等/复杂
            domain TEXT,        -- 领域：电商/金融/社交/工具等
            sort_order INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (company_id) REFERENCES companies (id)
        )
    ''')

    # 简历快照表（每次投递保存一份）
    c.execute('''
        CREATE TABLE IF NOT EXISTS resumes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            jd_summary TEXT,
            company_ids TEXT,   -- JSON数组，选中的公司ID列表
            project_ids TEXT,   -- JSON数组，项目ID列表
            note TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # AI设置表
    c.execute('''
        CREATE TABLE IF NOT EXISTS settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ai_provider TEXT DEFAULT 'openai',
            api_key TEXT,
            api_base TEXT,
            model_name TEXT DEFAULT 'gpt-4-vision-preview',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conn.commit()
    conn.close()

def get_db():
    conn = sqlite3.connect('resume.db')
    conn.row_factory = sqlite3.Row
    return conn

# 首页 - 项目列表
@app.route('/')
def index():
    conn = get_db()
    projects = conn.execute('SELECT * FROM projects ORDER BY created_at DESC').fetchall()
    conn.close()

    # 解析JSON字段
    project_list = []
    for p in projects:
        project_list.append({
            'id': p['id'],
            'title': p['title'],
            'company': p['company'],
            'period': p['period'],
            'description': p['description'][:100] + '...' if p['description'] and len(p['description']) > 100 else p['description'],
            'tech_stack': json.loads(p['tech_stack']) if p['tech_stack'] else [],
            'difficulty': p['difficulty'],
            'domain': p['domain']
        })

    return render_template('index.html', projects=project_list)

# 添加项目页面
@app.route('/project/new', methods=['GET', 'POST'])
def new_project():
    conn = get_db()

    if request.method == 'POST':
        title = request.form['title']
        company_id = request.form.get('company_id')
        company = request.form.get('company', '')
        period = request.form['period']
        description = request.form['description']
        tech_stack = [t.strip() for t in request.form['tech_stack'].split(',') if t.strip()]

        # 处理亮点（支持多行，每行一个亮点）
        highlights_raw = request.form['highlights'].strip().split('\n')
        highlights = []
        for h in highlights_raw:
            h = h.strip()
            if h:
                # 尝试提取标签（格式：内容 #标签1 #标签2）
                tags = re.findall(r'#(\w+)', h)
                content = re.sub(r'#\w+', '', h).strip()
                highlights.append({'content': content, 'tags': tags})

        metrics = request.form['metrics']
        difficulty = request.form['difficulty']
        domain = request.form['domain']

        # 如果选择了公司，获取公司名称
        if company_id:
            c = conn.execute('SELECT name FROM companies WHERE id = ?', (company_id,)).fetchone()
            if c:
                company = c['name']

        conn.execute('''
            INSERT INTO projects (company_id, title, company, period, description, tech_stack, highlights, metrics, difficulty, domain)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (company_id, title, company, period, description, json.dumps(tech_stack), json.dumps(highlights), metrics, difficulty, domain))
        conn.commit()
        conn.close()

        return redirect(url_for('index'))

    # GET 请求：获取公司列表
    companies = conn.execute('SELECT id, name, position FROM companies ORDER BY sort_order ASC').fetchall()
    conn.close()

    selected_company_id = request.args.get('company_id', type=int)

    return render_template('project_form.html', companies=companies, selected_company_id=selected_company_id)

# 编辑项目
@app.route('/project/<int:id>/edit', methods=['GET', 'POST'])
def edit_project(id):
    conn = get_db()

    if request.method == 'POST':
        title = request.form['title']
        company = request.form['company']
        period = request.form['period']
        description = request.form['description']
        tech_stack = [t.strip() for t in request.form['tech_stack'].split(',') if t.strip()]

        highlights_raw = request.form['highlights'].strip().split('\n')
        highlights = []
        for h in highlights_raw:
            h = h.strip()
            if h:
                tags = re.findall(r'#(\w+)', h)
                content = re.sub(r'#\w+', '', h).strip()
                highlights.append({'content': content, 'tags': tags})

        metrics = request.form['metrics']
        difficulty = request.form['difficulty']
        domain = request.form['domain']

        conn.execute('''
            UPDATE projects SET title=?, company=?, period=?, description=?,
            tech_stack=?, highlights=?, metrics=?, difficulty=?, domain=?
            WHERE id=?
        ''', (title, company, period, description, json.dumps(tech_stack), json.dumps(highlights), metrics, difficulty, domain, id))
        conn.commit()
        conn.close()

        return redirect(url_for('index'))

    project = conn.execute('SELECT * FROM projects WHERE id = ?', (id,)).fetchone()
    conn.close()

    if not project:
        return 'Project not found', 404

    project_dict = dict(project)
    project_dict['tech_stack'] = json.loads(project['tech_stack']) if project['tech_stack'] else []
    project_dict['highlights'] = json.loads(project['highlights']) if project['highlights'] else []

    return render_template('project_form.html', project=project_dict)

# 删除项目
@app.route('/project/<int:id>/delete', methods=['POST'])
def delete_project(id):
    conn = get_db()
    conn.execute('DELETE FROM projects WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

# 查看项目详情
@app.route('/project/<int:id>')
def view_project(id):
    conn = get_db()
    project = conn.execute('SELECT * FROM projects WHERE id = ?', (id,)).fetchone()
    conn.close()

    if not project:
        return 'Project not found', 404

    project_dict = dict(project)
    project_dict['tech_stack'] = json.loads(project['tech_stack']) if project['tech_stack'] else []
    project_dict['highlights'] = json.loads(project['highlights']) if project['highlights'] else []

    return render_template('project_detail.html', project=project_dict)

# JD匹配页面
@app.route('/matcher', methods=['GET', 'POST'])
def matcher():
    conn = get_db()
    all_projects = conn.execute('SELECT * FROM projects').fetchall()
    conn.close()

    matched_projects = []
    jd_text = ''
    keywords = []

    if request.method == 'POST':
        jd_text = request.form['jd_text']
        # 提取关键词（简单分词，可优化）
        # 后端开发常用技术关键词
        backend_keywords = [
            'Java', 'Python', 'Go', 'Golang', 'Node.js', 'C++', 'Rust',
            'Spring', 'SpringBoot', 'Django', 'Flask', 'FastAPI',
            'MySQL', 'PostgreSQL', 'MongoDB', 'Redis', 'Elasticsearch',
            'Kafka', 'RabbitMQ', 'RocketMQ',
            'Docker', 'Kubernetes', 'K8s', '微服务',
            '高并发', '分布式', '性能优化', '架构设计',
            'Linux', 'Nginx', 'Git'
        ]

        found_keywords = []
        for kw in backend_keywords:
            if kw.lower() in jd_text.lower():
                found_keywords.append(kw)
        keywords = found_keywords

        # 匹配项目
        for p in all_projects:
            score = 0
            matched_tags = []

            tech_stack = json.loads(p['tech_stack']) if p['tech_stack'] else []
            highlights = json.loads(p['highlights']) if p['highlights'] else []

            # 技术栈匹配
            for tech in tech_stack:
                if any(kw.lower() in tech.lower() for kw in keywords):
                    score += 2
                    matched_tags.append(tech)

            # 亮点标签匹配
            for h in highlights:
                for tag in h.get('tags', []):
                    if any(kw.lower() in tag.lower() for kw in keywords):
                        score += 1
                        matched_tags.append(tag)

            if score > 0:
                matched_projects.append({
                    'project': p,
                    'score': score,
                    'matched_tags': list(set(matched_tags))
                })

        # 按匹配度排序
        matched_projects.sort(key=lambda x: x['score'], reverse=True)

    return render_template('matcher.html',
                         projects=matched_projects,
                         jd_text=jd_text,
                         keywords=keywords,
                         all_count=len(all_projects))

# 生成简历页面
@app.route('/builder', methods=['GET', 'POST'])
def builder():
    conn = get_db()
    all_projects = conn.execute('SELECT * FROM projects ORDER BY created_at DESC').fetchall()
    all_companies = conn.execute('SELECT * FROM companies ORDER BY sort_order ASC').fetchall()

    # 获取基础信息
    profile_row = conn.execute('SELECT * FROM profile ORDER BY id DESC LIMIT 1').fetchone()
    profile = None
    if profile_row:
        profile = dict(profile_row)
        profile['education_awards'] = json.loads(profile['education_awards']) if profile['education_awards'] else []
        profile['skills'] = json.loads(profile['skills']) if profile['skills'] else {}

    if request.method == 'POST':
        resume_name = request.form['resume_name']
        jd_summary = request.form.get('jd_summary', '')
        company_ids = request.form.getlist('company_ids')
        project_ids = request.form.getlist('project_ids')
        include_profile = request.form.get('include_profile') == '1'
        note = request.form.get('note', '')

        # 保存简历快照
        conn.execute('''
            INSERT INTO resumes (name, jd_summary, company_ids, project_ids, note)
            VALUES (?, ?, ?, ?, ?)
        ''', (resume_name, jd_summary, json.dumps(company_ids), json.dumps(project_ids), note))
        conn.commit()

        # 获取选中的公司详情
        selected_companies = []
        for cid in company_ids:
            c = conn.execute('SELECT * FROM companies WHERE id = ?', (cid,)).fetchone()
            if c:
                c_dict = dict(c)
                c_dict['highlights'] = json.loads(c['highlights']) if c['highlights'] else []
                c_dict['tech_stack'] = json.loads(c['tech_stack']) if c['tech_stack'] else []
                selected_companies.append(c_dict)

        # 获取选中的项目详情
        selected_projects = []
        for pid in project_ids:
            p = conn.execute('SELECT * FROM projects WHERE id = ?', (pid,)).fetchone()
            if p:
                p_dict = dict(p)
                p_dict['tech_stack'] = json.loads(p['tech_stack']) if p['tech_stack'] else []
                p_dict['highlights'] = json.loads(p['highlights']) if p['highlights'] else []
                selected_projects.append(p_dict)

        conn.close()

        return render_template('resume_preview.html',
                             companies=selected_companies,
                             projects=selected_projects,
                             profile=profile if include_profile else None,
                             resume_name=resume_name,
                             jd_summary=jd_summary)

    conn.close()
    return render_template('builder.html', projects=all_projects, companies=all_companies, profile=profile)

# 简历历史
@app.route('/resumes')
def resumes():
    conn = get_db()
    resumes = conn.execute('SELECT * FROM resumes ORDER BY created_at DESC').fetchall()
    conn.close()
    return render_template('resumes.html', resumes=resumes)

# API：导出Markdown格式简历
@app.route('/api/export/<int:resume_id>')
def export_resume(resume_id):
    conn = get_db()
    resume = conn.execute('SELECT * FROM resumes WHERE id = ?', (resume_id,)).fetchone()

    if not resume:
        conn.close()
        return jsonify({'error': 'Resume not found'}), 404

    project_ids = json.loads(resume['project_ids'])
    projects = []
    for pid in project_ids:
        p = conn.execute('SELECT * FROM projects WHERE id = ?', (pid,)).fetchone()
        if p:
            p_dict = dict(p)
            p_dict['tech_stack'] = json.loads(p['tech_stack']) if p['tech_stack'] else []
            p_dict['highlights'] = json.loads(p['highlights']) if p['highlights'] else []
            projects.append(p_dict)

    conn.close()

    # 生成Markdown
    md = f"# {resume['name']}\n\n"
    if resume['jd_summary']:
        md += f"**目标岗位**：{resume['jd_summary']}\n\n"

    md += "## 项目经历\n\n"
    for p in projects:
        md += f"### {p['title']}\n"
        md += f"**{p['company']}** | {p['period']}\n\n"
        md += f"{p['description']}\n\n"

        if p['tech_stack']:
            md += f"**技术栈**：{', '.join(p['tech_stack'])}\n\n"

        if p['highlights']:
            md += "**核心成果**：\n"
            for h in p['highlights']:
                md += f"- {h['content']}\n"
            md += "\n"

        if p['metrics']:
            md += f"**数据指标**：{p['metrics']}\n\n"

    return jsonify({'markdown': md})

# ==================== 公司履历管理 ====================

# 公司履历列表
@app.route('/companies')
def companies():
    conn = get_db()
    companies = conn.execute('SELECT * FROM companies ORDER BY sort_order ASC, created_at DESC').fetchall()
    conn.close()

    company_list = []
    for c in companies:
        company_list.append({
            'id': c['id'],
            'name': c['name'],
            'position': c['position'],
            'period': c['period'],
            'location': c['location'],
            'is_current': c['is_current'],
            'summary': c['summary'][:80] + '...' if c['summary'] and len(c['summary']) > 80 else c['summary']
        })

    return render_template('companies.html', companies=company_list)

# 添加公司履历
@app.route('/company/new', methods=['GET', 'POST'])
def new_company():
    if request.method == 'POST':
        name = request.form['name']
        position = request.form['position']
        period = request.form['period']
        location = request.form['location']
        summary = request.form['summary']
        is_current = 1 if request.form.get('is_current') else 0

        # 处理工作亮点
        highlights_raw = request.form['highlights'].strip().split('\n')
        highlights = [h.strip() for h in highlights_raw if h.strip()]

        tech_stack = [t.strip() for t in request.form['tech_stack'].split(',') if t.strip()]

        conn = get_db()
        conn.execute('''
            INSERT INTO companies (name, position, period, location, summary, highlights, tech_stack, is_current)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (name, position, period, location, summary, json.dumps(highlights), json.dumps(tech_stack), is_current))
        conn.commit()
        conn.close()

        return redirect(url_for('companies'))

    return render_template('company_form.html')

# 编辑公司履历
@app.route('/company/<int:id>/edit', methods=['GET', 'POST'])
def edit_company(id):
    conn = get_db()

    if request.method == 'POST':
        name = request.form['name']
        position = request.form['position']
        period = request.form['period']
        location = request.form['location']
        summary = request.form['summary']
        is_current = 1 if request.form.get('is_current') else 0

        highlights_raw = request.form['highlights'].strip().split('\n')
        highlights = [h.strip() for h in highlights_raw if h.strip()]

        tech_stack = [t.strip() for t in request.form['tech_stack'].split(',') if t.strip()]

        conn.execute('''
            UPDATE companies SET name=?, position=?, period=?, location=?,
            summary=?, highlights=?, tech_stack=?, is_current=? WHERE id=?
        ''', (name, position, period, location, summary, json.dumps(highlights), json.dumps(tech_stack), is_current, id))
        conn.commit()
        conn.close()

        return redirect(url_for('companies'))

    company = conn.execute('SELECT * FROM companies WHERE id = ?', (id,)).fetchone()
    conn.close()

    if not company:
        return 'Company not found', 404

    company_dict = dict(company)
    company_dict['highlights'] = json.loads(company['highlights']) if company['highlights'] else []
    company_dict['tech_stack'] = json.loads(company['tech_stack']) if company['tech_stack'] else []

    return render_template('company_form.html', company=company_dict)

# 删除公司履历
@app.route('/company/<int:id>/delete', methods=['POST'])
def delete_company(id):
    conn = get_db()
    conn.execute('DELETE FROM companies WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('companies'))

# 查看公司详情及下属项目
@app.route('/company/<int:id>')
def view_company(id):
    conn = get_db()
    company = conn.execute('SELECT * FROM companies WHERE id = ?', (id,)).fetchone()

    if not company:
        conn.close()
        return 'Company not found', 404

    # 获取该公司的所有项目
    projects = conn.execute('SELECT * FROM projects WHERE company_id = ? ORDER BY sort_order ASC', (id,)).fetchall()

    conn.close()

    company_dict = dict(company)
    company_dict['highlights'] = json.loads(company['highlights']) if company['highlights'] else []
    company_dict['tech_stack'] = json.loads(company['tech_stack']) if company['tech_stack'] else []

    project_list = []
    for p in projects:
        p_dict = dict(p)
        p_dict['tech_stack'] = json.loads(p['tech_stack']) if p['tech_stack'] else []
        p_dict['highlights'] = json.loads(p['highlights']) if p['highlights'] else []
        project_list.append(p_dict)

    return render_template('company_detail.html', company=company_dict, projects=project_list)

# 编辑基础信息
@app.route('/profile/edit', methods=['GET', 'POST'])
def edit_profile():
    conn = get_db()

    if request.method == 'POST':
        name = request.form['name']
        gender = request.form['gender']
        hometown = request.form['hometown']
        phone = request.form['phone']
        email = request.form['email']
        target_position = request.form['target_position']
        target_city = request.form['target_city']

        school = request.form['school']
        degree = request.form['degree']
        major = request.form['major']
        education_period = request.form['education_period']

        awards_raw = request.form.get('education_awards', '').strip().split('\n')
        education_awards = [a.strip() for a in awards_raw if a.strip()]

        english_level = request.form['english_level']
        summary = request.form['summary']

        # 构建技能JSON
        skills = {}
        if request.form.get('skill_language'): skills['编程语言'] = request.form['skill_language']
        if request.form.get('skill_framework'): skills['后端框架'] = request.form['skill_framework']
        if request.form.get('skill_data'): skills['数据技术'] = request.form['skill_data']
        if request.form.get('skill_storage'): skills['存储缓存'] = request.form['skill_storage']
        if request.form.get('skill_cloud'): skills['云原生'] = request.form['skill_cloud']
        if request.form.get('skill_mq'): skills['中间件'] = request.form['skill_mq']

        # 检查是否已有记录
        existing = conn.execute('SELECT id FROM profile LIMIT 1').fetchone()

        if existing:
            conn.execute('''
                UPDATE profile SET
                    name=?, gender=?, hometown=?, phone=?, email=?,
                    target_position=?, target_city=?, school=?, degree=?,
                    major=?, education_period=?, education_awards=?, english_level=?,
                    skills=?, summary=?, updated_at=CURRENT_TIMESTAMP
                WHERE id=?
            ''', (name, gender, hometown, phone, email, target_position, target_city,
                  school, degree, major, education_period, json.dumps(education_awards),
                  english_level, json.dumps(skills), summary, existing['id']))
        else:
            conn.execute('''
                INSERT INTO profile (name, gender, hometown, phone, email,
                    target_position, target_city, school, degree, major,
                    education_period, education_awards, english_level, skills, summary)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (name, gender, hometown, phone, email, target_position, target_city,
                  school, degree, major, education_period, json.dumps(education_awards),
                  english_level, json.dumps(skills), summary))

        conn.commit()
        conn.close()
        return redirect(url_for('builder'))

    # GET 请求
    profile = conn.execute('SELECT * FROM profile LIMIT 1').fetchone()
    conn.close()

    profile_dict = None
    if profile:
        profile_dict = dict(profile)
        profile_dict['education_awards'] = json.loads(profile['education_awards']) if profile['education_awards'] else []
        profile_dict['skills'] = json.loads(profile['skills']) if profile['skills'] else {}
    
    return render_template('profile_form.html', profile=profile_dict)

# ==================== AI智能生成简历 ====================

# AI生成简历页面
@app.route('/ai-resume')
def ai_resume():
    return render_template('ai_resume.html')

# 设置页面
@app.route('/settings')
def settings():
    conn = get_db()
    settings_row = conn.execute('SELECT * FROM settings LIMIT 1').fetchone()
    conn.close()
    
    settings_dict = dict(settings_row) if settings_row else {}
    # 隐藏API Key的一部分
    if settings_dict.get('api_key'):
        key = settings_dict['api_key']
        settings_dict['api_key'] = key[:8] + '*' * (len(key) - 12) + key[-4:]
    
    return render_template('settings.html', settings=settings_dict)

# 保存设置
@app.route('/settings/save', methods=['POST'])
def save_settings():
    ai_provider = request.form['ai_provider']
    api_key = request.form['api_key']
    api_base = request.form.get('api_base', '')
    model_name = request.form.get('model_name', 'gpt-4-vision-preview')
    
    conn = get_db()
    
    # 检查是否已有设置
    existing = conn.execute('SELECT id FROM settings LIMIT 1').fetchone()
    
    if existing:
        # 如果api_key是掩码（包含*），则不更新
        if '*' in api_key:
            conn.execute('''
                UPDATE settings SET ai_provider=?, api_base=?, model_name=? WHERE id=?
            ''', (ai_provider, api_base, model_name, existing['id']))
        else:
            conn.execute('''
                UPDATE settings SET ai_provider=?, api_key=?, api_base=?, model_name=? WHERE id=?
            ''', (ai_provider, api_key, api_base, model_name, existing['id']))
    else:
        conn.execute('''
            INSERT INTO settings (ai_provider, api_key, api_base, model_name)
            VALUES (?, ?, ?, ?)
        ''', (ai_provider, api_key, api_base, model_name))
    
    conn.commit()
    conn.close()
    
    return redirect(url_for('settings'))

# 从图片生成简历（API）
@app.route('/api/ai/generate-from-image', methods=['POST'])
def generate_from_image():
    if 'jd_image' not in request.files:
        return jsonify({'success': False, 'error': '请上传图片'})
    
    file = request.files['jd_image']
    target_info = request.form.get('target_info', '')
    
    # 保存临时文件
    temp_path = os.path.join('/tmp', file.filename)
    file.save(temp_path)
    
    try:
        # 获取设置
        conn = get_db()
        settings_row = conn.execute('SELECT * FROM settings LIMIT 1').fetchone()
        
        if not settings_row or not settings_row['api_key']:
            return jsonify({'success': False, 'error': '请先配置AI API Key'})
        
        # 转换为字典
        settings = dict(settings_row)
        
        # 调用AI分析图片
        jd_info = analyze_jd_image(temp_path, settings)
        
        # 匹配项目
        result = match_and_generate_resume(jd_info, target_info, conn)
        conn.close()
        
        return jsonify(result)
        
    finally:
        # 清理临时文件
        if os.path.exists(temp_path):
            os.remove(temp_path)

# 从文本生成简历（API）
@app.route('/api/ai/generate-from-text', methods=['POST'])
def generate_from_text():
    data = request.get_json()
    jd_text = data.get('jd_text', '')
    target_info = data.get('target_info', '')
    
    conn = get_db()
    settings_row = conn.execute('SELECT * FROM settings LIMIT 1').fetchone()
    
    if not settings_row or not settings_row['api_key']:
        return jsonify({'success': False, 'error': '请先配置AI API Key'})
    
    # 转换为字典
    settings = dict(settings_row)
    
    # 调用AI分析文本
    jd_info = analyze_jd_text(jd_text, settings)
    
    # 匹配项目
    result = match_and_generate_resume(jd_info, target_info, conn)
    conn.close()
    
    return jsonify(result)

# 保存AI生成的简历
@app.route('/api/ai/save-resume', methods=['POST'])
def save_ai_resume():
    data = request.get_json()
    
    conn = get_db()
    
    # 保存简历
    conn.execute('''
        INSERT INTO resumes (name, jd_summary, company_ids, project_ids, note)
        VALUES (?, ?, ?, ?, ?)
    ''', (
        f"AI生成-{data['jd_info'].get('position', '简历')}",
        data['jd_summary'],
        json.dumps(data.get('selected_company_ids', [])),
        json.dumps(data.get('selected_project_ids', [])),
        'AI自动生成'
    ))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True})

# 测试AI连接
@app.route('/api/test-ai-connection', methods=['POST'])
def test_ai_connection():
    conn = get_db()
    settings_row = conn.execute('SELECT * FROM settings LIMIT 1').fetchone()
    conn.close()
    
    if not settings_row or not settings_row['api_key']:
        return jsonify({'success': False, 'error': '未配置API Key'})
    
    try:
        # 转换为字典
        settings = dict(settings_row)
        result = test_ai_api(settings)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

# AI分析相关函数
def analyze_jd_image(image_path, settings):
    """使用AI分析JD图片"""
    import base64
    
    # 读取图片并转为base64
    with open(image_path, 'rb') as f:
        image_base64 = base64.b64encode(f.read()).decode('utf-8')
    
    # 构建提示词
    prompt = """请分析这张招聘JD图片，提取以下信息并以JSON格式返回：
{
    "position": "岗位名称",
    "company": "公司名称",
    "keywords": ["关键词1", "关键词2", ...],
    "requirements": ["要求1", "要求2", ...],
    "tech_stack": ["技术1", "技术2", ...],
    "seniority": "经验要求（如：3-5年）",
    "salary": "薪资范围（如有）"
}

只返回JSON，不要有其他文字。"""
    
    # 根据配置调用不同的API
    if settings['ai_provider'] == 'openai':
        return call_openai_vision(image_base64, prompt, settings)
    elif settings['ai_provider'] == 'kimi':
        return call_kimi_vision(image_base64, prompt, settings)
    else:
        return call_openai_compatible_vision(image_base64, prompt, settings)

def analyze_jd_text(jd_text, settings):
    """使用AI分析JD文本"""
    prompt = f"""请分析以下招聘JD，提取关键信息并以JSON格式返回：

JD内容：
{jd_text}

请提取以下信息并以JSON格式返回：
{{
    "position": "岗位名称",
    "company": "公司名称",
    "keywords": ["关键词1", "关键词2", ...],
    "requirements": ["要求1", "要求2", ...],
    "tech_stack": ["技术1", "技术2", ...],
    "seniority": "经验要求",
    "salary": "薪资范围"
}}

只返回JSON，不要有其他文字。"""
    
    if settings['ai_provider'] == 'openai':
        return call_openai_text(prompt, settings)
    elif settings['ai_provider'] == 'kimi':
        return call_kimi_text(prompt, settings)
    else:
        return call_openai_compatible_text(prompt, settings)

def call_openai_vision(image_base64, prompt, settings):
    """调用OpenAI Vision API"""
    import urllib.request
    import ssl
    
    api_base = settings.get('api_base', 'https://api.openai.com/v1')
    model = settings.get('model_name', 'gpt-4-vision-preview')
    
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {settings["api_key"]}'
    }
    
    data = {
        'model': model,
        'messages': [
            {
                'role': 'user',
                'content': [
                    {'type': 'text', 'text': prompt},
                    {
                        'type': 'image_url',
                        'image_url': {
                            'url': f'data:image/jpeg;base64,{image_base64}'
                        }
                    }
                ]
            }
        ],
        'max_tokens': 1000
    }
    
    req = urllib.request.Request(
        f'{api_base}/chat/completions',
        data=json.dumps(data).encode(),
        headers=headers,
        method='POST'
    )
    
    # 禁用SSL验证（如果需要）
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    
    with urllib.request.urlopen(req, context=ctx, timeout=60) as response:
        result = json.loads(response.read().decode())
        content = result['choices'][0]['message']['content']
        return parse_ai_response(content)

def call_kimi_vision(image_base64, prompt, settings):
    """调用Kimi Vision API"""
    # Kimi API与OpenAI兼容
    settings['api_base'] = settings.get('api_base', 'https://api.moonshot.cn/v1')
    if not settings.get('model_name'):
        settings['model_name'] = 'moonshot-v1-8k-vision-preview'
    return call_openai_vision(image_base64, prompt, settings)

def call_openai_text(prompt, settings):
    """调用OpenAI文本API"""
    import urllib.request
    import ssl
    
    api_base = settings.get('api_base', 'https://api.openai.com/v1')
    model = settings.get('model_name', 'gpt-4')
    api_key = settings.get('api_key', '')
    
    # 构造完整请求信息用于调试
    full_url = f'{api_base}/chat/completions'
    
    # 判断 Authorization 格式：Kimi coding API 不需要 Bearer 前缀
    auth_header = api_key if 'kimi.com' in api_base else f'Bearer {api_key}'
    
    headers = {
        'Content-Type': 'application/json',
        'Authorization': auth_header
    }
    data = {
        'model': model,
        'messages': [{'role': 'user', 'content': prompt}],
        'max_tokens': 1000
    }
    
    # 保存调试信息到settings供返回
    settings['_debug_request'] = {
        'url': full_url,
        'headers': {k: v if k != 'Authorization' else f'Bearer {v[:10]}...' for k, v in headers.items()},
        'body': data
    }
    
    req = urllib.request.Request(
        full_url,
        data=json.dumps(data).encode(),
        headers=headers,
        method='POST'
    )
    
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    
    with urllib.request.urlopen(req, context=ctx, timeout=60) as response:
        result = json.loads(response.read().decode())
        content = result['choices'][0]['message']['content']
        return parse_ai_response(content)

def call_kimi_text(prompt, settings):
    """调用Kimi文本API"""
    settings['api_base'] = settings.get('api_base', 'https://api.moonshot.cn/v1')
    if not settings.get('model_name'):
        settings['model_name'] = 'moonshot-v1-8k'
    return call_openai_text(prompt, settings)

def call_openai_compatible_vision(image_base64, prompt, settings):
    """调用兼容OpenAI的Vision API"""
    return call_openai_vision(image_base64, prompt, settings)

def call_openai_compatible_text(prompt, settings):
    """调用兼容OpenAI的文本API"""
    return call_openai_text(prompt, settings)

def parse_ai_response(content):
    """解析AI返回的JSON"""
    try:
        # 尝试直接解析
        return json.loads(content)
    except:
        # 尝试从代码块中提取
        import re
        json_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', content, re.DOTALL)
        if json_match:
            return json.loads(json_match.group(1))
        # 尝试直接提取JSON对象
        json_match = re.search(r'\{.*\}', content, re.DOTALL)
        if json_match:
            return json.loads(json_match.group())
        raise ValueError(f'无法解析AI响应：{content}')

def test_ai_api(settings):
    """测试AI API连接"""
    try:
        prompt = "你好，请回复'连接成功'"
        
        # 调试信息
        debug_info = f"Provider: {settings.get('ai_provider')}, API: {settings.get('api_base')}, Model: {settings.get('model_name')}"
        
        if settings.get('ai_provider') == 'openai':
            result = call_openai_text(prompt, settings)
        elif settings.get('ai_provider') == 'kimi':
            result = call_kimi_text(prompt, settings)
        else:
            result = call_openai_text(prompt, settings)
        
        return {'success': True, 'message': '连接成功', 'debug': debug_info, 'request': settings.get('_debug_request')}
    except Exception as e:
        import traceback
        return {'success': False, 'error': str(e), 'debug': debug_info, 'request': settings.get('_debug_request'), 'traceback': traceback.format_exc()}

def match_and_generate_resume(jd_info, target_info, conn):
    """匹配项目并生成简历"""
    # 获取所有项目
    projects = conn.execute('SELECT * FROM projects').fetchall()
    companies = conn.execute('SELECT * FROM companies').fetchall()
    profile = conn.execute('SELECT * FROM profile LIMIT 1').fetchone()
    
    # 计算匹配度
    keywords = jd_info.get('keywords', []) + jd_info.get('tech_stack', [])
    keywords = [k.lower() for k in keywords]
    
    matched_projects = []
    for p in projects:
        score = 0
        p_tech = json.loads(p['tech_stack']) if p['tech_stack'] else []
        p_highlights = json.loads(p['highlights']) if p['highlights'] else []
        
        # 技术栈匹配
        for tech in p_tech:
            if any(kw in tech.lower() for kw in keywords):
                score += 2
        
        # 亮点标签匹配
        for h in p_highlights:
            for tag in h.get('tags', []):
                if any(kw in tag.lower() for kw in keywords):
                    score += 1
        
        # 描述匹配
        for kw in keywords:
            if kw in p['description'].lower():
                score += 1
        
        if score > 0:
            matched_projects.append({
                'id': p['id'],
                'title': p['title'],
                'company': p['company'],
                'score': score,
                'match_reason': f'匹配{score}个关键词'
            })
    
    # 排序并选择前5个
    matched_projects.sort(key=lambda x: x['score'], reverse=True)
    selected_projects = matched_projects[:5]
    
    # 确定要包含的公司
    selected_company_ids = set()
    for p in selected_projects:
        # 查找项目所属公司
        for c in companies:
            if p['company'] == c['name']:
                selected_company_ids.add(c['id'])
    
    # 生成简历Markdown
    resume_md = generate_resume_markdown(jd_info, selected_projects, companies, profile, conn)
    
    return {
        'success': True,
        'jd_info': jd_info,
        'matched_projects': selected_projects,
        'selected_project_ids': [p['id'] for p in selected_projects],
        'selected_company_ids': list(selected_company_ids),
        'resume_markdown': resume_md
    }

def generate_resume_markdown(jd_info, projects, companies, profile, conn):
    """生成简历Markdown"""
    md = f"# {profile['name'] if profile else '简历'} - {jd_info.get('position', '后端开发工程师')}\n\n"
    
    # 个人信息
    if profile:
        md += f"**{profile['name']}** | {profile['gender']} | {profile['hometown']}\n\n"
        md += f"{profile['phone']} | {profile['email']}\n\n"
        md += f"期望岗位：{profile['target_position']} | 期望城市：{profile['target_city']}\n\n"
    
    # 个人优势
    if profile and profile['summary']:
        md += f"## 个人优势\n\n{profile['summary']}\n\n"
    
    # 专业技能
    if profile and profile['skills']:
        md += "## 专业技能\n\n"
        skills = json.loads(profile['skills']) if isinstance(profile['skills'], str) else profile['skills']
        for category, items in skills.items():
            md += f"- **{category}**：{items}\n"
        md += "\n"
    
    # 教育背景
    if profile:
        md += f"## 教育背景\n\n"
        md += f"**{profile['school']}** | {profile['degree']} | {profile['major']}\n\n"
        md += f"{profile['education_period']}\n\n"
        if profile['education_awards']:
            awards = json.loads(profile['education_awards']) if isinstance(profile['education_awards'], str) else profile['education_awards']
            for award in awards:
                md += f"- {award}\n"
        md += "\n"
    
    # 工作经历
    md += "## 工作经历\n\n"
    for company_id in set(p['company'] for p in projects):
        company = next((c for c in companies if c['name'] == company_id), None)
        if company:
            md += f"### {company['name']} | {company['position']}\n\n"
            md += f"{company['period']}\n\n"
            if company['summary']:
                md += f"{company['summary']}\n\n"
            
            # 该公司的项目
            company_projects = [p for p in projects if p['company'] == company['name']]
            for p in company_projects:
                proj = conn.execute('SELECT * FROM projects WHERE id = ?', (p['id'],)).fetchone()
                if proj:
                    md += f"**{proj['title']}**\n\n"
                    md += f"{proj['description']}\n\n"
                    if proj['metrics']:
                        md += f"*{proj['metrics']}*\n\n"
    
    return md

# Jinja2 过滤器
@app.template_filter('from_json')
def from_json(value):
    if isinstance(value, str):
        return json.loads(value)
    return value

if __name__ == '__main__':
    init_db()
    app.run(debug=False, host='0.0.0.0', port=5000, threaded=True)
