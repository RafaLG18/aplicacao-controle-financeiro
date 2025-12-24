"""Script para popular o banco de dados com dados de exemplo"""
from app import create_app, db
from app.models import Expense
from datetime import datetime, timedelta
import random

def populate_database():
    """Adiciona gastos de exemplo ao banco de dados"""
    app = create_app('development')

    with app.app_context():
        # Limpar dados existentes (opcional)
        print("Limpando dados existentes...")
        Expense.query.delete()
        db.session.commit()

        # Dados de exemplo
        expenses_data = [
            # Últimos 30 dias
            {'amount': 45.50, 'description': 'Almoço no restaurante', 'category': 'Alimentação', 'days_ago': 1},
            {'amount': 120.00, 'description': 'Compras no supermercado', 'category': 'Alimentação', 'days_ago': 2},
            {'amount': 25.00, 'description': 'Uber para o trabalho', 'category': 'Transporte', 'days_ago': 3},
            {'amount': 1500.00, 'description': 'Aluguel do apartamento', 'category': 'Moradia', 'days_ago': 5},
            {'amount': 80.00, 'description': 'Cinema com a família', 'category': 'Lazer', 'days_ago': 6},
            {'amount': 200.00, 'description': 'Consulta médica', 'category': 'Saúde', 'days_ago': 7},
            {'amount': 350.00, 'description': 'Curso online de Python', 'category': 'Educação', 'days_ago': 8},
            {'amount': 65.00, 'description': 'Jantar pizza delivery', 'category': 'Alimentação', 'days_ago': 9},
            {'amount': 150.00, 'description': 'Combustível', 'category': 'Transporte', 'days_ago': 10},
            {'amount': 40.00, 'description': 'Café da manhã na padaria', 'category': 'Alimentação', 'days_ago': 11},
            {'amount': 300.00, 'description': 'Conta de luz', 'category': 'Moradia', 'days_ago': 12},
            {'amount': 100.00, 'description': 'Show de música', 'category': 'Lazer', 'days_ago': 13},
            {'amount': 180.00, 'description': 'Farmácia - medicamentos', 'category': 'Saúde', 'days_ago': 14},
            {'amount': 250.00, 'description': 'Livros técnicos', 'category': 'Educação', 'days_ago': 15},
            {'amount': 55.00, 'description': 'Lanche na praça', 'category': 'Alimentação', 'days_ago': 16},
            {'amount': 30.00, 'description': 'Estacionamento', 'category': 'Transporte', 'days_ago': 17},
            {'amount': 200.00, 'description': 'Conta de água', 'category': 'Moradia', 'days_ago': 18},
            {'amount': 120.00, 'description': 'Streaming (Netflix, Spotify)', 'category': 'Lazer', 'days_ago': 19},
            {'amount': 90.00, 'description': 'Academia mensal', 'category': 'Saúde', 'days_ago': 20},
            {'amount': 75.00, 'description': 'Material de escritório', 'category': 'Outros', 'days_ago': 21},
            {'amount': 85.00, 'description': 'Churrasco com amigos', 'category': 'Alimentação', 'days_ago': 22},
            {'amount': 50.00, 'description': 'Taxi para casa', 'category': 'Transporte', 'days_ago': 23},
            {'amount': 400.00, 'description': 'Internet fibra', 'category': 'Moradia', 'days_ago': 24},
            {'amount': 60.00, 'description': 'Ingresso parque', 'category': 'Lazer', 'days_ago': 25},
            {'amount': 150.00, 'description': 'Exames laboratoriais', 'category': 'Saúde', 'days_ago': 26},
            {'amount': 500.00, 'description': 'Matrícula curso inglês', 'category': 'Educação', 'days_ago': 27},
            {'amount': 95.00, 'description': 'Jantar romântico', 'category': 'Alimentação', 'days_ago': 28},
            {'amount': 180.00, 'description': 'Manutenção do carro', 'category': 'Transporte', 'days_ago': 29},
            {'amount': 70.00, 'description': 'Presente aniversário', 'category': 'Outros', 'days_ago': 30},
        ]

        # Adicionar gastos ao banco
        print("Adicionando gastos de exemplo...")
        for expense_data in expenses_data:
            days_ago = expense_data.pop('days_ago')
            expense_date = datetime.now().date() - timedelta(days=days_ago)

            expense = Expense(
                amount=expense_data['amount'],
                description=expense_data['description'],
                category=expense_data['category'],
                date=expense_date
            )
            db.session.add(expense)

        db.session.commit()
        print(f"✅ {len(expenses_data)} gastos adicionados com sucesso!")

        # Mostrar resumo
        total = db.session.query(db.func.sum(Expense.amount)).scalar()
        print(f"💰 Total de gastos: R$ {total:.2f}")

if __name__ == '__main__':
    populate_database()
