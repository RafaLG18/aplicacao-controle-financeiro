from flask import render_template, request, redirect, url_for, flash, jsonify, current_app, make_response
from app import db
from app.models import Expense, CATEGORIES
from datetime import datetime, timedelta
from sqlalchemy import func
from calendar import monthrange
from werkzeug.utils import secure_filename
import locale
import csv
import io

# Configurar localização para português
try:
    locale.setlocale(locale.LC_TIME, 'pt_BR.UTF-8')
except:
    pass

@current_app.route('/')
def index():
    """Dashboard com estatísticas e gráficos"""
    # Estatísticas gerais
    total_expenses = db.session.query(func.sum(Expense.amount)).scalar() or 0
    expense_count = Expense.query.count()
    avg_expense = (total_expenses / expense_count) if expense_count > 0 else 0

    # Últimos 5 gastos
    recent_expenses = Expense.query.order_by(Expense.date.desc()).limit(5).all()

    return render_template('index.html',
                         total_expenses=total_expenses,
                         expense_count=expense_count,
                         avg_expense=avg_expense,
                         recent_expenses=recent_expenses)

@current_app.route('/expenses')
def expenses():
    """Lista de gastos com filtros"""
    # Filtros
    category = request.args.get('category', '')
    start_date = request.args.get('start_date', '')
    end_date = request.args.get('end_date', '')
    search = request.args.get('search', '')

    # Query base
    query = Expense.query

    # Aplicar filtros
    if category:
        query = query.filter_by(category=category)

    if start_date:
        start = datetime.strptime(start_date, '%Y-%m-%d').date()
        query = query.filter(Expense.date >= start)

    if end_date:
        end = datetime.strptime(end_date, '%Y-%m-%d').date()
        query = query.filter(Expense.date <= end)

    if search:
        query = query.filter(Expense.description.contains(search))

    # Ordenar por data (mais recente primeiro)
    all_expenses = query.order_by(Expense.date.desc()).all()

    return render_template('expenses.html',
                         expenses=all_expenses,
                         categories=CATEGORIES,
                         filters={
                             'category': category,
                             'start_date': start_date,
                             'end_date': end_date,
                             'search': search
                         })

@current_app.route('/expenses/new', methods=['GET', 'POST'])
def new_expense():
    """Adicionar novo gasto"""
    if request.method == 'POST':
        try:
            # Validar e converter dados
            amount = float(request.form['amount'])
            if amount <= 0:
                flash('O valor deve ser maior que zero!', 'danger')
                return redirect(url_for('new_expense'))

            description = request.form['description'].strip()
            if not description:
                flash('A descrição é obrigatória!', 'danger')
                return redirect(url_for('new_expense'))

            category = request.form['category']
            if category not in CATEGORIES:
                flash('Categoria inválida!', 'danger')
                return redirect(url_for('new_expense'))

            expense_date = datetime.strptime(request.form['date'], '%Y-%m-%d').date()

            # Criar gasto
            expense = Expense(
                amount=amount,
                description=description,
                category=category,
                date=expense_date
            )

            db.session.add(expense)
            db.session.commit()

            flash(f'Gasto de R$ {amount:.2f} adicionado com sucesso!', 'success')
            return redirect(url_for('index'))

        except ValueError as e:
            flash(f'Erro nos dados fornecidos: {str(e)}', 'danger')
            return redirect(url_for('new_expense'))
        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao adicionar gasto: {str(e)}', 'danger')
            return redirect(url_for('new_expense'))

    # GET: mostrar formulário
    return render_template('expense_form.html',
                         expense=None,
                         categories=CATEGORIES,
                         today=datetime.now().strftime('%Y-%m-%d'))

@current_app.route('/expenses/<int:id>/edit', methods=['GET', 'POST'])
def edit_expense(id):
    """Editar gasto existente"""
    expense = Expense.query.get_or_404(id)

    if request.method == 'POST':
        try:
            # Validar e atualizar dados
            amount = float(request.form['amount'])
            if amount <= 0:
                flash('O valor deve ser maior que zero!', 'danger')
                return redirect(url_for('edit_expense', id=id))

            description = request.form['description'].strip()
            if not description:
                flash('A descrição é obrigatória!', 'danger')
                return redirect(url_for('edit_expense', id=id))

            category = request.form['category']
            if category not in CATEGORIES:
                flash('Categoria inválida!', 'danger')
                return redirect(url_for('edit_expense', id=id))

            expense_date = datetime.strptime(request.form['date'], '%Y-%m-%d').date()

            # Atualizar gasto
            expense.amount = amount
            expense.description = description
            expense.category = category
            expense.date = expense_date

            db.session.commit()

            flash(f'Gasto atualizado com sucesso!', 'success')
            return redirect(url_for('expenses'))

        except ValueError as e:
            flash(f'Erro nos dados fornecidos: {str(e)}', 'danger')
            return redirect(url_for('edit_expense', id=id))
        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao atualizar gasto: {str(e)}', 'danger')
            return redirect(url_for('edit_expense', id=id))

    # GET: mostrar formulário preenchido
    return render_template('expense_form.html',
                         expense=expense,
                         categories=CATEGORIES,
                         today=datetime.now().strftime('%Y-%m-%d'))

@current_app.route('/expenses/<int:id>/delete', methods=['POST'])
def delete_expense(id):
    """Deletar gasto"""
    try:
        expense = Expense.query.get_or_404(id)
        description = expense.description

        db.session.delete(expense)
        db.session.commit()

        flash(f'Gasto "{description}" deletado com sucesso!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Erro ao deletar gasto: {str(e)}', 'danger')

    return redirect(url_for('expenses'))

@current_app.route('/expenses/monthly')
@current_app.route('/expenses/monthly/<int:year>/<int:month>')
def monthly_expenses(year=None, month=None):
    """Visualização de gastos por mês"""
    # Se ano/mês não fornecidos, usar mês atual
    if year is None or month is None:
        now = datetime.now()
        year = now.year
        month = now.month

    # Validar mês
    if month < 1 or month > 12:
        flash('Mês inválido!', 'danger')
        return redirect(url_for('monthly_expenses'))

    # Calcular primeiro e último dia do mês
    first_day = datetime(year, month, 1).date()
    last_day_num = monthrange(year, month)[1]
    last_day = datetime(year, month, last_day_num).date()

    # Buscar gastos do mês
    month_expenses = Expense.query.filter(
        Expense.date >= first_day,
        Expense.date <= last_day
    ).order_by(Expense.date.desc()).all()

    # Estatísticas do mês
    total_month = sum(e.amount for e in month_expenses)
    count_month = len(month_expenses)
    avg_month = (total_month / count_month) if count_month > 0 else 0

    # Gastos por categoria
    category_totals = db.session.query(
        Expense.category,
        func.sum(Expense.amount).label('total'),
        func.count(Expense.id).label('count')
    ).filter(
        Expense.date >= first_day,
        Expense.date <= last_day
    ).group_by(Expense.category).all()

    categories_data = {
        cat: {'total': float(total), 'count': count}
        for cat, total, count in category_totals
    }

    # Calcular mês anterior para comparação
    if month == 1:
        prev_year, prev_month = year - 1, 12
    else:
        prev_year, prev_month = year, month - 1

    prev_first = datetime(prev_year, prev_month, 1).date()
    prev_last_num = monthrange(prev_year, prev_month)[1]
    prev_last = datetime(prev_year, prev_month, prev_last_num).date()

    total_prev_month = db.session.query(func.sum(Expense.amount))\
        .filter(Expense.date >= prev_first, Expense.date <= prev_last)\
        .scalar() or 0

    # Calcular variação percentual
    if total_prev_month > 0:
        variation = ((total_month - total_prev_month) / total_prev_month) * 100
    else:
        variation = 0 if total_month == 0 else 100

    # Calcular próximo mês
    if month == 12:
        next_year, next_month = year + 1, 1
    else:
        next_year, next_month = year, month + 1

    # Nome do mês em português
    month_names = [
        'Janeiro', 'Fevereiro', 'Março', 'Abril', 'Maio', 'Junho',
        'Julho', 'Agosto', 'Setembro', 'Outubro', 'Novembro', 'Dezembro'
    ]
    month_name = month_names[month - 1]

    return render_template('monthly_expenses.html',
                         year=year,
                         month=month,
                         month_name=month_name,
                         expenses=month_expenses,
                         total_month=total_month,
                         count_month=count_month,
                         avg_month=avg_month,
                         categories_data=categories_data,
                         total_prev_month=total_prev_month,
                         variation=variation,
                         prev_year=prev_year,
                         prev_month=prev_month,
                         next_year=next_year,
                         next_month=next_month,
                         categories=CATEGORIES)

@current_app.route('/api/expenses/stats')
def expense_stats():
    """API JSON para estatísticas e gráficos"""
    # Gastos por categoria
    category_stats = db.session.query(
        Expense.category,
        func.sum(Expense.amount).label('total')
    ).group_by(Expense.category).all()

    categories_data = [
        {'name': cat, 'total': float(total)}
        for cat, total in category_stats
    ]

    # Gastos dos últimos 30 dias
    thirty_days_ago = datetime.now().date() - timedelta(days=30)
    recent_expenses = db.session.query(
        Expense.date,
        func.sum(Expense.amount).label('total')
    ).filter(Expense.date >= thirty_days_ago)\
     .group_by(Expense.date)\
     .order_by(Expense.date).all()

    daily_data = [
        {'date': date.isoformat(), 'total': float(total)}
        for date, total in recent_expenses
    ]

    # Estatísticas mensais
    current_month_start = datetime.now().replace(day=1).date()
    current_month_total = db.session.query(func.sum(Expense.amount))\
        .filter(Expense.date >= current_month_start).scalar() or 0

    return jsonify({
        'categories': categories_data,
        'daily': daily_data,
        'current_month_total': float(current_month_total)
    })

@current_app.route('/expenses/export/csv')
@current_app.route('/expenses/export/csv/<int:year>/<int:month>')
def export_expenses_csv(year=None, month=None):
    """Exportar gastos para CSV"""
    # Se ano/mês especificados, filtrar por mês
    if year and month:
        first_day = datetime(year, month, 1).date()
        last_day_num = monthrange(year, month)[1]
        last_day = datetime(year, month, last_day_num).date()

        expenses = Expense.query.filter(
            Expense.date >= first_day,
            Expense.date <= last_day
        ).order_by(Expense.date).all()

        filename = f"gastos_{year}_{month:02d}.csv"
    else:
        # Exportar todos os gastos
        expenses = Expense.query.order_by(Expense.date.desc()).all()
        filename = f"gastos_todos_{datetime.now().strftime('%Y%m%d')}.csv"

    # Criar CSV em memória
    output = io.StringIO()
    writer = csv.writer(output, delimiter=';')

    # Cabeçalho
    writer.writerow(['Data', 'Descrição', 'Categoria', 'Valor'])

    # Dados
    for expense in expenses:
        writer.writerow([
            expense.date.strftime('%d/%m/%Y'),
            expense.description,
            expense.category,
            f"{expense.amount:.2f}".replace('.', ',')
        ])

    # Preparar resposta
    output.seek(0)
    response = make_response(output.getvalue())
    response.headers['Content-Type'] = 'text/csv; charset=utf-8'
    response.headers['Content-Disposition'] = f'attachment; filename={filename}'

    return response

@current_app.route('/expenses/import', methods=['GET', 'POST'])
def import_expenses():
    """Importar gastos de arquivo CSV"""
    if request.method == 'POST':
        # Verificar se arquivo foi enviado
        if 'file' not in request.files:
            flash('Nenhum arquivo selecionado!', 'danger')
            return redirect(url_for('import_expenses'))

        file = request.files['file']

        if file.filename == '':
            flash('Nenhum arquivo selecionado!', 'danger')
            return redirect(url_for('import_expenses'))

        if not file.filename.endswith('.csv'):
            flash('O arquivo deve ser um CSV!', 'danger')
            return redirect(url_for('import_expenses'))

        try:
            # Ler arquivo CSV
            stream = io.StringIO(file.stream.read().decode('utf-8'), newline=None)
            csv_reader = csv.reader(stream, delimiter=';')

            # Pular cabeçalho
            next(csv_reader, None)

            imported_count = 0
            errors = []

            for row_num, row in enumerate(csv_reader, start=2):
                try:
                    if len(row) < 4:
                        errors.append(f"Linha {row_num}: dados insuficientes")
                        continue

                    # Parsear dados
                    date_str = row[0].strip()
                    description = row[1].strip()
                    category = row[2].strip()
                    amount_str = row[3].strip().replace(',', '.')

                    # Validações
                    if not description:
                        errors.append(f"Linha {row_num}: descrição vazia")
                        continue

                    if category not in CATEGORIES:
                        errors.append(f"Linha {row_num}: categoria '{category}' inválida")
                        continue

                    # Converter data (aceita dd/mm/yyyy ou yyyy-mm-dd)
                    try:
                        if '/' in date_str:
                            expense_date = datetime.strptime(date_str, '%d/%m/%Y').date()
                        else:
                            expense_date = datetime.strptime(date_str, '%Y-%m-%d').date()
                    except ValueError:
                        errors.append(f"Linha {row_num}: data inválida '{date_str}'")
                        continue

                    # Converter valor
                    try:
                        amount = float(amount_str)
                        if amount <= 0:
                            errors.append(f"Linha {row_num}: valor deve ser maior que zero")
                            continue
                    except ValueError:
                        errors.append(f"Linha {row_num}: valor inválido '{amount_str}'")
                        continue

                    # Criar gasto
                    expense = Expense(
                        date=expense_date,
                        description=description,
                        category=category,
                        amount=amount
                    )

                    db.session.add(expense)
                    imported_count += 1

                except Exception as e:
                    errors.append(f"Linha {row_num}: {str(e)}")

            # Salvar no banco
            if imported_count > 0:
                db.session.commit()
                flash(f'{imported_count} gastos importados com sucesso!', 'success')

            # Mostrar erros se houver
            if errors:
                error_msg = f"{len(errors)} erros encontrados: " + "; ".join(errors[:5])
                if len(errors) > 5:
                    error_msg += f" (e mais {len(errors) - 5} erros...)"
                flash(error_msg, 'warning')

            if imported_count > 0:
                return redirect(url_for('expenses'))

        except Exception as e:
            db.session.rollback()
            flash(f'Erro ao processar arquivo: {str(e)}', 'danger')
            return redirect(url_for('import_expenses'))

    # GET: mostrar formulário
    return render_template('import_expenses.html', categories=CATEGORIES)

@current_app.route('/expenses/import/template')
def download_csv_template():
    """Download de template CSV de exemplo"""
    output = io.StringIO()
    writer = csv.writer(output, delimiter=';')

    # Cabeçalho
    writer.writerow(['Data', 'Descrição', 'Categoria', 'Valor'])

    # Exemplos
    writer.writerow(['25/12/2024', 'Almoço no restaurante', 'Alimentação', '45,50'])
    writer.writerow(['26/12/2024', 'Uber para casa', 'Transporte', '25,00'])
    writer.writerow(['27/12/2024', 'Netflix', 'Lazer', '39,90'])

    # Preparar resposta
    output.seek(0)
    response = make_response(output.getvalue())
    response.headers['Content-Type'] = 'text/csv; charset=utf-8'
    response.headers['Content-Disposition'] = 'attachment; filename=modelo_gastos.csv'

    return response
