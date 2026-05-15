from flask import Flask, render_template, request, redirect, url_for
import json
import os
from datetime import datetime, timedelta

app = Flask(__name__)

# Функции для работы с файлом
def load_entries():
    if os.path.exists('entries.json'):
        with open('entries.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_entries(entries):
    with open('entries.json', 'w', encoding='utf-8') as f:
        json.dump(entries, f, ensure_ascii=False, indent=2)

# Загружаем записи
entries = load_entries()

# Главная страница
@app.route('/')
def index():
    return render_template('index.html', entries=entries)

# Просмотр одной записи
@app.route('/entry/<int:entry_id>')
def detail(entry_id):
    for entry in entries:
        if entry['id'] == entry_id:
            return render_template('detail.html', entry=entry)
    return 'Запись не найдена', 404

# Добавление записи
@app.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        
        # Новый ID
        if entries:
            new_id = max(e['id'] for e in entries) + 1
        else:
            new_id = 1
        
        # Новая запись
        new_entry = {
            'id': new_id,
            'title': title,
            'content': content,
            'date': datetime.now().strftime('%d.%m.%Y %H:%M')
        }
        
        entries.append(new_entry)
        save_entries(entries)
        return redirect('/')
    
    return render_template('add.html')

# Редактирование
@app.route('/edit/<int:entry_id>', methods=['GET', 'POST'])
def edit(entry_id):
    for i, entry in enumerate(entries):
        if entry['id'] == entry_id:
            if request.method == 'POST':
                entries[i]['title'] = request.form['title']
                entries[i]['content'] = request.form['content']
                save_entries(entries)
                return redirect('/')
            return render_template('edit.html', entry=entry)
    return 'Запись не найдена', 404

# Удаление
@app.route('/delete/<int:entry_id>', methods=['POST'])
def delete(entry_id):
    for i, entry in enumerate(entries):
        if entry['id'] == entry_id:
            entries.pop(i)
            save_entries(entries)
            break
    return redirect('/')

# Поиск
@app.route('/search')
def search():
    query = request.args.get('q', '').lower()
    if query:
        filtered = [e for e in entries if query in e['title'].lower()]
    else:
        filtered = entries
    return render_template('index.html', entries=filtered)

# Фильтр по неделе
@app.route('/filter/week')
def filter_week():
    week_ago = datetime.now() - timedelta(days=7)
    filtered = []
    
    for entry in entries:
        try:
            entry_date = datetime.strptime(entry['date'], '%d.%m.%Y %H:%M')
            if entry_date >= week_ago:
                filtered.append(entry)
        except:
            pass
    
    return render_template('index.html', entries=filtered)

# Запуск
if __name__ == '__main__':
    app.run(debug=True)
