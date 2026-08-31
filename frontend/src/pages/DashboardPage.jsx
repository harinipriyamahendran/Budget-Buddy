import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { authApi, financeApi } from '../services/api';

const API_BASE_URL = 'http://127.0.0.1:8000/api';

const DashboardPage = () => {
  const navigate = useNavigate();
  const { user, logout, token } = useAuth();

  const [incomes, setIncomes] = useState([]);
  const [expenses, setExpenses] = useState([]);
  const [budgets, setBudgets] = useState([]);
  const [savingsGoals, setSavingsGoals] = useState([]);
  const [notifications, setNotifications] = useState([]);
  const [reports, setReports] = useState([]);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [activeTab, setActiveTab] = useState('expense');
  const [actionSuccess, setActionSuccess] = useState('');
  const [deletingId, setDeletingId] = useState(null);

  const [newExpense, setNewExpense] = useState({
    amount: '',
    category: 'Food',
    date: new Date().toISOString().slice(0, 10),
    description: '',
  });

  const [newIncome, setNewIncome] = useState({
    amount: '',
    income_type: 'Pocket Money',
    date: new Date().toISOString().slice(0, 10),
    description: '',
  });

  const loadDashboardData = async () => {
    setLoading(true);
    setError('');

    try {
      // Authentication check is kept in the background.
      await authApi.getProtected();

      const [
        incRes,
        expRes,
        budRes,
        savRes,
        notifRes,
        repRes,
      ] = await Promise.all([
        financeApi.getIncomes(),
        financeApi.getExpenses(),
        financeApi.getBudgets(),
        financeApi.getSavingsGoals(),
        financeApi.getNotifications(),
        financeApi.getReports(),
      ]);

      setIncomes(incRes);
      setExpenses(expRes);
      setBudgets(budRes);
      setSavingsGoals(savRes);
      setNotifications(notifRes);
      setReports(repRes);
    } catch (err) {
      console.error('Failed to load dashboard data:', err);

      if (err.response && err.response.status === 401) {
        logout();
        navigate('/login');
        return;
      }

      setError('Unable to load your financial data. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDashboardData();
  }, []);

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const showSuccess = (message) => {
    setActionSuccess(message);

    setTimeout(() => {
      setActionSuccess('');
    }, 3000);
  };

  const handleAddExpense = async (e) => {
    e.preventDefault();

    try {
      await financeApi.createExpense({
        ...newExpense,
        amount: parseFloat(newExpense.amount),
      });

      setNewExpense({
        amount: '',
        category: 'Food',
        date: new Date().toISOString().slice(0, 10),
        description: '',
      });

      const expRes = await financeApi.getExpenses();
      setExpenses(expRes);

      showSuccess('Expense added successfully.');
    } catch (err) {
      console.error(err);
      setError('Failed to add expense. Please check the amount and try again.');
    }
  };

  const handleAddIncome = async (e) => {
    e.preventDefault();

    try {
      await financeApi.createIncome({
        ...newIncome,
        amount: parseFloat(newIncome.amount),
      });

      setNewIncome({
        amount: '',
        income_type: 'Pocket Money',
        date: new Date().toISOString().slice(0, 10),
        description: '',
      });

      const incRes = await financeApi.getIncomes();
      setIncomes(incRes);

      showSuccess('Income added successfully.');
    } catch (err) {
      console.error(err);
      setError('Failed to add income. Please check the amount and try again.');
    }
  };

  const handleDeleteExpense = async (id) => {
    const confirmed = window.confirm(
      'Are you sure you want to delete this expense?'
    );

    if (!confirmed) return;

    setDeletingId(`expense-${id}`);

    try {
      const response = await fetch(
        `${API_BASE_URL}/expenses/${id}/`,
        {
          method: 'DELETE',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${token}`,
          },
        }
      );

      if (!response.ok && response.status !== 204) {
        throw new Error('Unable to delete expense.');
      }

      setExpenses((current) =>
        current.filter((item) => item.id !== id)
      );

      showSuccess('Expense deleted successfully.');
    } catch (err) {
      console.error(err);
      setError(
        'Unable to delete this expense. Please check the backend API.'
      );
    } finally {
      setDeletingId(null);
    }
  };

  const handleDeleteIncome = async (id) => {
    const confirmed = window.confirm(
      'Are you sure you want to delete this income?'
    );

    if (!confirmed) return;

    setDeletingId(`income-${id}`);

    try {
      const response = await fetch(
        `${API_BASE_URL}/incomes/${id}/`,
        {
          method: 'DELETE',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${token}`,
          },
        }
      );

      if (!response.ok && response.status !== 204) {
        throw new Error('Unable to delete income.');
      }

      setIncomes((current) =>
        current.filter((item) => item.id !== id)
      );

      showSuccess('Income deleted successfully.');
    } catch (err) {
      console.error(err);
      setError(
        'Unable to delete this income. Please check the backend API.'
      );
    } finally {
      setDeletingId(null);
    }
  };

  const totalIncome = incomes.reduce(
    (sum, item) => sum + parseFloat(item.amount || 0),
    0
  );

  const totalExpenses = expenses.reduce(
    (sum, item) => sum + parseFloat(item.amount || 0),
    0
  );

  const netBalance = totalIncome - totalExpenses;

  if (loading) {
    return (
      <div className="loading-screen">
        <div className="spinner"></div>
        <h2>Loading BudgetBuddy...</h2>
      </div>
    );
  }

  return (
    <div className="dashboard-container">

      {/* Navigation */}
      <header className="navbar">
        <div className="nav-brand">
          <span className="brand-icon">💰</span>
          <h2>BudgetBuddy</h2>
        </div>

        <div className="nav-user-info">
          <div className="user-meta">
            <span className="meta-username">
              👤 {user?.username || 'Student'}
            </span>

            <span className="meta-role badge-role">
              {user?.role || 'Student'}
            </span>
          </div>

          <button
            onClick={handleLogout}
            className="btn btn-outline-logout"
          >
            Sign Out
          </button>
        </div>
      </header>

      <main className="dashboard-main">

        {/* Welcome Section */}
        <section className="welcome-section">
          <div>
            <h1>
              Welcome back, {user?.username || 'Student'} 👋
            </h1>

            <p>
              Manage your income, expenses and savings in one place.
            </p>
          </div>
        </section>

        {/* Alerts */}
        {actionSuccess && (
          <div className="alert alert-success">
            {actionSuccess}
          </div>
        )}

        {error && (
          <div className="alert alert-error">
            {error}
          </div>
        )}

        {/* Financial Overview */}
        <section className="stats-grid">

          <div className="stat-card stat-income">
            <div className="stat-label">Total Income</div>

            <div className="stat-val">
              ₹
              {totalIncome.toLocaleString('en-IN', {
                minimumFractionDigits: 2,
              })}
            </div>

            <div className="stat-sub">
              {incomes.length} income entries
            </div>
          </div>

          <div className="stat-card stat-expense">
            <div className="stat-label">Total Expenses</div>

            <div className="stat-val">
              ₹
              {totalExpenses.toLocaleString('en-IN', {
                minimumFractionDigits: 2,
              })}
            </div>

            <div className="stat-sub">
              {expenses.length} expense entries
            </div>
          </div>

          <div className="stat-card stat-balance">
            <div className="stat-label">Available Balance</div>

            <div
              className={`stat-val ${
                netBalance >= 0 ? 'positive' : 'negative'
              }`}
            >
              ₹
              {netBalance.toLocaleString('en-IN', {
                minimumFractionDigits: 2,
              })}
            </div>

            <div className="stat-sub">
              {netBalance >= 0
                ? 'Available funds'
                : 'Please review spending'}
            </div>
          </div>

          <div className="stat-card stat-goals">
            <div className="stat-label">Savings Goals</div>

            <div className="stat-val">
              {savingsGoals.length}
            </div>

            <div className="stat-sub">
              Active savings goals
            </div>
          </div>

        </section>

        {/* Main Content */}
        <div className="dashboard-content-grid">

          <div className="content-column-main">

            {/* Add Transaction */}
            <div className="card card-action">

              <div className="card-header">
                <h3>Add Transaction</h3>

                <div className="tab-buttons">

                  <button
                    className={`btn-tab ${
                      activeTab === 'expense' ? 'active' : ''
                    }`}
                    onClick={() => setActiveTab('expense')}
                  >
                    Add Expense
                  </button>

                  <button
                    className={`btn-tab ${
                      activeTab === 'income' ? 'active' : ''
                    }`}
                    onClick={() => setActiveTab('income')}
                  >
                    Add Income
                  </button>

                </div>
              </div>

              <div className="card-body">

                {activeTab === 'expense' ? (
                  <form
                    onSubmit={handleAddExpense}
                    className="inline-form"
                  >

                    <input
                      type="number"
                      step="0.01"
                      min="0"
                      placeholder="Amount (₹)"
                      value={newExpense.amount}
                      onChange={(e) =>
                        setNewExpense({
                          ...newExpense,
                          amount: e.target.value,
                        })
                      }
                      required
                    />

                    <select
                      value={newExpense.category}
                      onChange={(e) =>
                        setNewExpense({
                          ...newExpense,
                          category: e.target.value,
                        })
                      }
                    >
                      <option value="Food">
                        Food & Dining
                      </option>

                      <option value="Travel">
                        Travel / Transit
                      </option>

                      <option value="Education">
                        Education & Books
                      </option>

                      <option value="Entertainment">
                        Entertainment
                      </option>

                      <option value="Other">
                        Other
                      </option>
                    </select>

                    <input
                      type="text"
                      placeholder="Description"
                      value={newExpense.description}
                      onChange={(e) =>
                        setNewExpense({
                          ...newExpense,
                          description: e.target.value,
                        })
                      }
                    />

                    <button
                      type="submit"
                      className="btn btn-primary"
                    >
                      Add Expense
                    </button>

                  </form>
                ) : (
                  <form
                    onSubmit={handleAddIncome}
                    className="inline-form"
                  >

                    <input
                      type="number"
                      step="0.01"
                      min="0"
                      placeholder="Amount (₹)"
                      value={newIncome.amount}
                      onChange={(e) =>
                        setNewIncome({
                          ...newIncome,
                          amount: e.target.value,
                        })
                      }
                      required
                    />

                    <input
                      type="text"
                      placeholder="Income Source"
                      value={newIncome.income_type}
                      onChange={(e) =>
                        setNewIncome({
                          ...newIncome,
                          income_type: e.target.value,
                        })
                      }
                      required
                    />

                    <input
                      type="text"
                      placeholder="Description"
                      value={newIncome.description}
                      onChange={(e) =>
                        setNewIncome({
                          ...newIncome,
                          description: e.target.value,
                        })
                      }
                    />

                    <button
                      type="submit"
                      className="btn btn-primary"
                    >
                      Add Income
                    </button>

                  </form>
                )}

              </div>
            </div>

            {/* Recent Expenses */}
            <div className="card">

              <div className="card-header">
                <h3>
                  Recent Expenses ({expenses.length})
                </h3>
              </div>

              <div className="card-body">

                {expenses.length === 0 ? (
                  <p className="empty-text">
                    No expenses recorded yet.
                  </p>
                ) : (
                  <table className="data-table">

                    <thead>
                      <tr>
                        <th>Category</th>
                        <th>Description</th>
                        <th>Date</th>
                        <th className="text-right">
                          Amount
                        </th>
                        <th className="text-right">
                          Action
                        </th>
                      </tr>
                    </thead>

                    <tbody>

                      {expenses.map((item) => (
                        <tr key={item.id}>

                          <td>
                            <span className="badge badge-category">
                              {item.category}
                            </span>
                          </td>

                          <td>
                            {item.description || '—'}
                          </td>

                          <td>
                            {item.date}
                          </td>

                          <td className="text-right amount-negative">
                            -₹
                            {parseFloat(item.amount).toFixed(2)}
                          </td>

                          <td className="text-right">

                            <button
                              type="button"
                              className="btn btn-delete"
                              onClick={() =>
                                handleDeleteExpense(item.id)
                              }
                              disabled={
                                deletingId ===
                                `expense-${item.id}`
                              }
                            >
                              {deletingId ===
                              `expense-${item.id}`
                                ? 'Deleting...'
                                : 'Delete'}
                            </button>

                          </td>

                        </tr>
                      ))}

                    </tbody>

                  </table>
                )}

              </div>
            </div>

            {/* Income List */}
            <div className="card">

              <div className="card-header">
                <h3>
                  Income ({incomes.length})
                </h3>
              </div>

              <div className="card-body">

                {incomes.length === 0 ? (
                  <p className="empty-text">
                    No income sources added yet.
                  </p>
                ) : (
                  <table className="data-table">

                    <thead>
                      <tr>
                        <th>Source</th>
                        <th>Description</th>
                        <th>Date</th>
                        <th className="text-right">
                          Amount
                        </th>
                        <th className="text-right">
                          Action
                        </th>
                      </tr>
                    </thead>

                    <tbody>

                      {incomes.map((item) => (
                        <tr key={item.id}>

                          <td>
                            <span className="badge badge-income">
                              {item.income_type}
                            </span>
                          </td>

                          <td>
                            {item.description || '—'}
                          </td>

                          <td>
                            {item.date}
                          </td>

                          <td className="text-right amount-positive">
                            +₹
                            {parseFloat(item.amount).toFixed(2)}
                          </td>

                          <td className="text-right">

                            <button
                              type="button"
                              className="btn btn-delete"
                              onClick={() =>
                                handleDeleteIncome(item.id)
                              }
                              disabled={
                                deletingId ===
                                `income-${item.id}`
                              }
                            >
                              {deletingId ===
                              `income-${item.id}`
                                ? 'Deleting...'
                                : 'Delete'}
                            </button>

                          </td>

                        </tr>
                      ))}

                    </tbody>

                  </table>
                )}

              </div>
            </div>

          </div>

          {/* Sidebar */}
          <div className="content-column-sidebar">

            {/* Budgets */}
            <div className="card">

              <div className="card-header">
                <h3>
                  Monthly Budgets ({budgets.length})
                </h3>
              </div>

              <div className="card-body">

                {budgets.length === 0 ? (
                  <p className="empty-text">
                    No budgets defined yet.
                  </p>
                ) : (
                  budgets.map((budget) => (
                    <div
                      key={budget.id}
                      className="budget-item"
                    >

                      <div className="budget-title">
                        <strong>
                          {budget.category}
                        </strong>

                        <span>
                          ₹
                          {parseFloat(
                            budget.allocated_amount
                          ).toFixed(2)}
                        </span>
                      </div>

                      <div className="budget-sub">
                        Month: {budget.month}
                      </div>

                    </div>
                  ))
                )}

              </div>
            </div>

            {/* Savings Goals */}
            <div className="card">

              <div className="card-header">
                <h3>
                  Savings Goals ({savingsGoals.length})
                </h3>
              </div>

              <div className="card-body">

                {savingsGoals.length === 0 ? (
                  <p className="empty-text">
                    No savings goals set.
                  </p>
                ) : (
                  savingsGoals.map((goal) => {

                    const saved = parseFloat(
                      goal.amount_saved || 0
                    );

                    const target = parseFloat(
                      goal.target_amount || 1
                    );

                    const percentage = Math.min(
                      100,
                      Math.round((saved / target) * 100)
                    );

                    return (
                      <div
                        key={goal.id}
                        className="goal-item"
                      >

                        <div className="goal-title">

                          <strong>
                            {goal.goal_name}
                          </strong>

                          <span>
                            {percentage}%
                          </span>

                        </div>

                        <div className="progress-bar">

                          <div
                            className="progress-fill"
                            style={{
                              width: `${percentage}%`,
                            }}
                          ></div>

                        </div>

                        <div className="goal-sub">

                          ₹{saved.toFixed(2)} saved of ₹
                          {target.toFixed(2)}

                          {goal.target_date && (
                            <span>
                              {' '}
                              • Due {goal.target_date}
                            </span>
                          )}

                        </div>

                      </div>
                    );
                  })
                )}

              </div>
            </div>

            {/* Notifications */}
            <div className="card">

              <div className="card-header">
                <h3>
                  Notifications ({notifications.length})
                </h3>
              </div>

              <div className="card-body">

                {notifications.length === 0 ? (
                  <p className="empty-text">
                    No notifications.
                  </p>
                ) : (
                  notifications.map((notification) => (
                    <div
                      key={notification.id}
                      className="notification-item"
                    >

                      <div className="notif-title">
                        🔔 {notification.title}
                      </div>

                      <div className="notif-message">
                        {notification.message}
                      </div>

                    </div>
                  ))
                )}

              </div>
            </div>

            {/* Reports */}
            <div className="card">

              <div className="card-header">
                <h3>
                  Reports ({reports.length})
                </h3>
              </div>

              <div className="card-body">

                {reports.length === 0 ? (
                  <p className="empty-text">
                    No reports generated.
                  </p>
                ) : (
                  reports.map((report) => (
                    <div
                      key={report.id}
                      className="report-item"
                    >

                      <strong>
                        📊 {report.report_type}
                      </strong>

                      <p>
                        {report.period_start} to{' '}
                        {report.period_end}
                      </p>

                    </div>
                  ))
                )}

              </div>
            </div>

          </div>

        </div>

      </main>
    </div>
  );
};

export default DashboardPage;