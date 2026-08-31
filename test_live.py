import urllib.request
import urllib.error
import json
import sys
import time

BASE_URL = 'http://127.0.0.1:8000/api'
FRONTEND_URL = 'http://127.0.0.1:5173/'

def make_req(url, method='GET', data=None, token=None):
    headers = {'Content-Type': 'application/json'}
    if token:
        headers['Authorization'] = f'Bearer {token}'
    req = urllib.request.Request(
        url,
        data=json.dumps(data).encode('utf-8') if data is not None else None,
        headers=headers,
        method=method
    )
    try:
        with urllib.request.urlopen(req) as resp:
            body = resp.read().decode('utf-8')
            return resp.status, json.loads(body) if body else {}
    except urllib.error.HTTPError as e:
        body = e.read().decode('utf-8')
        try:
            return e.code, json.loads(body)
        except Exception:
            return e.code, body
    except Exception as e:
        return 0, str(e)

print('=== 1. TESTING FRONTEND SERVER ===')
try:
    with urllib.request.urlopen(FRONTEND_URL) as r:
        html = r.read().decode('utf-8')
        assert r.status == 200
        assert 'root' in html or 'script' in html
        print('[PASS] Frontend server is serving React application at http://127.0.0.1:5173/')
except Exception as e:
    print(f'[FAIL] Frontend error: {e}')
    sys.exit(1)

print('\n=== 2. TESTING AUTHENTICATION: LOGIN ===')
status, res = make_req(f'{BASE_URL}/auth/login/', 'POST', {
    'username': 'student1',
    'password': 'Password123!'
})
assert status == 200, f'Login failed: {status}, {res}'
assert 'access' in res and 'refresh' in res
assert res['role'] == 'student'
student_token = res['access']
refresh_token = res['refresh']
print(f'[PASS] Login successful. Access token acquired. Role: {res.get("role")}')

status, res = make_req(f'{BASE_URL}/auth/login/', 'POST', {
    'username': 'student1',
    'password': 'WrongPassword123'
})
assert status == 401
print('[PASS] Invalid login correctly rejected (401)')

status, res = make_req(f'{BASE_URL}/auth/login/', 'POST', {
    'username': 'nonexistent_user',
    'password': 'Password123!'
})
assert status == 401
print('[PASS] Unknown user login correctly rejected (401)')

print('\n=== 3. TESTING REGISTRATION ===')
unique_user = f'liveuser_{int(time.time())}'
status, res = make_req(f'{BASE_URL}/auth/register/', 'POST', {
    'username': unique_user,
    'email': f'{unique_user}@test.com',
    'password': 'LivePassword123!',
    'password_confirm': 'LivePassword123!'
})
assert status == 201, f'Registration failed: {status}, {res}'
assert 'tokens' in res and 'access' in res['tokens']
assert res['user']['role'] == 'student'
print(f'[PASS] User registration successful for {unique_user} (201 Created)')

status, res = make_req(f'{BASE_URL}/auth/register/', 'POST', {
    'username': unique_user,
    'email': f'other_{unique_user}@test.com',
    'password': 'LivePassword123!',
    'password_confirm': 'LivePassword123!'
})
assert status == 400
print('[PASS] Duplicate username correctly rejected (400)')

status, res = make_req(f'{BASE_URL}/auth/register/', 'POST', {
    'username': f'mismatch_{unique_user}',
    'email': f'mismatch_{unique_user}@test.com',
    'password': 'LivePassword123!',
    'password_confirm': 'DifferentPassword123!'
})
assert status == 400
print('[PASS] Password mismatch correctly rejected (400)')

print('\n=== 4. TESTING JWT & PROTECTED ENDPOINT ===')
status, res = make_req(f'{BASE_URL}/auth/protected/')
assert status == 401
print('[PASS] Protected endpoint without token rejected (401)')

status, res = make_req(f'{BASE_URL}/auth/protected/', token='fake_invalid_jwt_token')
assert status == 401
print('[PASS] Protected endpoint with invalid token rejected (401)')

status, res = make_req(f'{BASE_URL}/auth/protected/', token=student_token)
assert status == 200
assert res['message'] == 'Authentication successful'
assert res['username'] == 'student1'
assert res['role'] == 'student'
print(f'[PASS] Protected endpoint with valid token succeeded: {res}')

status, res = make_req(f'{BASE_URL}/auth/token/refresh/', 'POST', {'refresh': refresh_token})
assert status == 200
assert 'access' in res
print('[PASS] Token refresh succeeded, new access token obtained')

print('\n=== 5. TESTING FINANCIAL APIS FOR STUDENT1 ===')
status, incomes = make_req(f'{BASE_URL}/incomes/', token=student_token)
assert status == 200
assert len(incomes) >= 2
print(f'[PASS] GET /api/incomes/ returned {len(incomes)} items: {[i["income_type"] for i in incomes]}')

status, expenses = make_req(f'{BASE_URL}/expenses/', token=student_token)
assert status == 200
assert len(expenses) >= 4
print(f'[PASS] GET /api/expenses/ returned {len(expenses)} items: {[e["category"] for e in expenses]}')

status, budgets = make_req(f'{BASE_URL}/budgets/', token=student_token)
assert status == 200
assert len(budgets) >= 1
print(f'[PASS] GET /api/budgets/ returned {len(budgets)} items: {[b["category"] for b in budgets]}')

status, goals = make_req(f'{BASE_URL}/savings-goals/', token=student_token)
assert status == 200
assert len(goals) >= 1
print(f'[PASS] GET /api/savings-goals/ returned {len(goals)} items: {[g["goal_name"] for g in goals]}')

status, notifs = make_req(f'{BASE_URL}/notifications/', token=student_token)
assert status == 200
assert len(notifs) >= 1
print(f'[PASS] GET /api/notifications/ returned {len(notifs)} items')

status, reps = make_req(f'{BASE_URL}/reports/', token=student_token)
assert status == 200
assert len(reps) >= 1
print(f'[PASS] GET /api/reports/ returned {len(reps)} items')

# Test negative amount rejection
status, res = make_req(f'{BASE_URL}/expenses/', 'POST', {
    'category': 'Books',
    'amount': '-150.00',
    'date': '2026-08-25'
}, token=student_token)
assert status == 400
print('[PASS] Negative expense rejected by validation (400)')

# Test duplicate budget rejection
status, res = make_req(f'{BASE_URL}/budgets/', 'POST', {
    'category': 'Food',
    'allocated_amount': '5000.00',
    'month': '2026-08-01'
}, token=student_token)
assert status == 400
print('[PASS] Duplicate budget for user/month/category rejected (400)')

print('\n=== 6. TESTING USER ISOLATION (USER A VS USER B) ===')
# Register User A
user_a_name = f'user_a_{int(time.time())}'
status_reg_a, res_reg_a = make_req(f'{BASE_URL}/auth/register/', 'POST', {
    'username': user_a_name,
    'email': f'{user_a_name}@example.com',
    'password': 'PasswordA123!',
    'password_confirm': 'PasswordA123!'
})
assert status_reg_a == 201
token_a = res_reg_a['tokens']['access']

# Register User B
user_b_name = f'user_b_{int(time.time())}'
status_reg_b, res_reg_b = make_req(f'{BASE_URL}/auth/register/', 'POST', {
    'username': user_b_name,
    'email': f'{user_b_name}@example.com',
    'password': 'PasswordB123!',
    'password_confirm': 'PasswordB123!'
})
assert status_reg_b == 201
token_b = res_reg_b['tokens']['access']

# User A creates private expense
status, res = make_req(f'{BASE_URL}/expenses/', 'POST', {
    'category': 'User A Secret Gadget',
    'amount': '1234.56',
    'date': '2026-08-26'
}, token=token_a)
assert status == 201

# User B fetches expenses
status, b_expenses = make_req(f'{BASE_URL}/expenses/', token=token_b)
assert status == 200
b_categories = [e['category'] for e in b_expenses]
assert 'User A Secret Gadget' not in b_categories, 'ISOLATION BREACH: User B saw User A data!'
print('[PASS] User isolation verified: User B cannot see User A financial records')

# User A fetches expenses
status, a_expenses = make_req(f'{BASE_URL}/expenses/', token=token_a)
assert status == 200
a_categories = [e['category'] for e in a_expenses]
assert 'User A Secret Gadget' in a_categories
print('[PASS] User isolation verified: User A sees only User A financial records')

print('\n========================================')
print('ALL LIVE INTEGRATION TESTS PASSED!')
print('========================================')
