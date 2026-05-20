import os
import bcrypt
import psycopg2
from dotenv import load_dotenv
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken, AccessToken

load_dotenv()

def get_db():
    return psycopg2.connect(
        host=os.getenv('SUPABASE_DB_HOST'),
        dbname=os.getenv('SUPABASE_DB_NAME'),
        user=os.getenv('SUPABASE_DB_USER'),
        password=os.getenv('SUPABASE_DB_PASSWORD'),
        port=os.getenv('SUPABASE_DB_PORT'),
        sslmode='require'
    )

@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    data = request.data
    full_name = data.get('full_name')
    phone_number = data.get('phone_number')
    password = data.get('password')

    if not full_name or not phone_number or not password:
        return Response({'error': 'All fields are required'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        conn = get_db()
        cur = conn.cursor()

        cur.execute('SELECT phone_number FROM users WHERE phone_number = %s', (phone_number,))
        existing = cur.fetchone()

        if existing:
            cur.close()
            conn.close()
            return Response({'error': 'Phone number already registered'}, status=status.HTTP_400_BAD_REQUEST)

        hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

        cur.execute(
            'INSERT INTO users (full_name, phone_number, password) VALUES (%s, %s, %s) RETURNING id',
            (full_name, phone_number, hashed)
        )
        user_id = cur.fetchone()[0]

        cur.execute(
            'INSERT INTO accounts (user_id, phone_number, balance) VALUES (%s, %s, %s)',
            (user_id, phone_number, 10000.00)
        )

        cur.execute(
            'INSERT INTO transactions (sender_phone, receiver_phone, amount, type, description, status) VALUES (%s, %s, %s, %s, %s, %s)',
            ('SYSTEM', phone_number, 10000.00, 'CREDIT', 'Welcome Bonus', 'SUCCESS')
        )

        conn.commit()
        cur.close()
        conn.close()

        refresh = RefreshToken()
        refresh['user_id'] = str(user_id)
        refresh['phone'] = phone_number
        refresh['name'] = full_name

        return Response({
            'token': str(refresh.access_token),
            'user': {'full_name': full_name, 'phone_number': phone_number}
        }, status=status.HTTP_201_CREATED)

    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([AllowAny])
def login_user(request):
    data = request.data
    phone_number = data.get('phone_number')
    password = data.get('password')

    if not phone_number or not password:
        return Response({'error': 'All fields are required'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        conn = get_db()
        cur = conn.cursor()

        cur.execute('SELECT id, full_name, password FROM users WHERE phone_number = %s', (phone_number,))
        user = cur.fetchone()

        cur.close()
        conn.close()

        if not user:
            return Response({'error': 'Phone number not found'}, status=status.HTTP_400_BAD_REQUEST)

        user_id, full_name, hashed_password = user

        valid = bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))

        if not valid:
            return Response({'error': 'Wrong password'}, status=status.HTTP_400_BAD_REQUEST)

        refresh = RefreshToken()
        refresh['user_id'] = str(user_id)
        refresh['phone'] = phone_number
        refresh['name'] = full_name

        return Response({
            'token': str(refresh.access_token),
            'user': {'full_name': full_name, 'phone_number': phone_number}
        })

    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_account(request):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')

    if not token:
        return Response({'error': 'No token provided'}, status=status.HTTP_401_UNAUTHORIZED)

    try:
        decoded = AccessToken(token)
        phone = decoded['phone']

        conn = get_db()
        cur = conn.cursor()

        cur.execute('SELECT phone_number, balance FROM accounts WHERE phone_number = %s', (phone,))
        account = cur.fetchone()

        cur.close()
        conn.close()

        if not account:
            return Response({'error': 'Account not found'}, status=status.HTTP_404_NOT_FOUND)

        return Response({'phone_number': account[0], 'balance': float(account[1])})

    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([AllowAny])
def send_money(request):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')

    if not token:
        return Response({'error': 'No token provided'}, status=status.HTTP_401_UNAUTHORIZED)

    try:
        decoded = AccessToken(token)
        sender_phone = decoded['phone']

        data = request.data
        receiver_phone = data.get('receiver_phone')
        amount = float(data.get('amount', 0))
        description = data.get('description', 'Transfer')

        if not receiver_phone or not amount:
            return Response({'error': 'Receiver and amount are required'}, status=status.HTTP_400_BAD_REQUEST)

        if sender_phone == receiver_phone:
            return Response({'error': 'You cannot send money to yourself'}, status=status.HTTP_400_BAD_REQUEST)

        if amount <= 0:
            return Response({'error': 'Amount must be greater than zero'}, status=status.HTTP_400_BAD_REQUEST)

        conn = get_db()
        cur = conn.cursor()

        cur.execute('SELECT balance FROM accounts WHERE phone_number = %s', (sender_phone,))
        sender = cur.fetchone()

        if not sender:
            cur.close()
            conn.close()
            return Response({'error': 'Sender account not found'}, status=status.HTTP_404_NOT_FOUND)

        if float(sender[0]) < amount:
            cur.close()
            conn.close()
            return Response({'error': 'Insufficient balance'}, status=status.HTTP_400_BAD_REQUEST)

        cur.execute('SELECT balance FROM accounts WHERE phone_number = %s', (receiver_phone,))
        receiver = cur.fetchone()

        if not receiver:
            cur.close()
            conn.close()
            return Response({'error': 'Receiver account not found'}, status=status.HTTP_404_NOT_FOUND)

        cur.execute('UPDATE accounts SET balance = balance - %s WHERE phone_number = %s', (amount, sender_phone))
        cur.execute('UPDATE accounts SET balance = balance + %s WHERE phone_number = %s', (amount, receiver_phone))

        # DEBIT record for sender
        cur.execute(
            'INSERT INTO transactions (sender_phone, receiver_phone, amount, type, description, status) VALUES (%s, %s, %s, %s, %s, %s)',
            (sender_phone, receiver_phone, amount, 'DEBIT', description, 'SUCCESS')
        )

        # CREDIT record for receiver
        cur.execute(
            'INSERT INTO transactions (sender_phone, receiver_phone, amount, type, description, status) VALUES (%s, %s, %s, %s, %s, %s)',
            (sender_phone, receiver_phone, amount, 'CREDIT', description, 'SUCCESS')
        )

        conn.commit()
        cur.close()
        conn.close()

        return Response({'message': 'Transfer successful'})

    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_history(request):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')

    if not token:
        return Response({'error': 'No token provided'}, status=status.HTTP_401_UNAUTHORIZED)

    try:
        decoded = AccessToken(token)
        phone = decoded['phone']

        conn = get_db()
        cur = conn.cursor()

        cur.execute(
            '''SELECT id, sender_phone, receiver_phone, amount, type,
               description, status, created_at
               FROM transactions
               WHERE (sender_phone = %s AND type = 'DEBIT')
               OR (receiver_phone = %s AND type = 'CREDIT')
               ORDER BY created_at DESC''',
            (phone, phone)
        )
        rows = cur.fetchall()

        cur.close()
        conn.close()

        transactions = []
        for row in rows:
            transactions.append({
                'id': str(row[0]),
                'sender_phone': row[1],
                'receiver_phone': row[2],
                'amount': float(row[3]),
                'type': row[4],
                'description': row[5],
                'status': row[6],
                'created_at': str(row[7])
            })

        return Response(transactions)

    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([AllowAny])
def verify_account(request):
    phone_number = request.data.get('phone_number')

    if not phone_number:
        return Response({'error': 'Phone number required'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute('SELECT full_name FROM users WHERE phone_number = %s', (phone_number,))
        user = cur.fetchone()
        cur.close()
        conn.close()

        if not user:
            return Response({'error': 'Account not found'}, status=status.HTTP_404_NOT_FOUND)

        return Response({'full_name': user[0], 'phone_number': phone_number})

    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)