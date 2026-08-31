import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

const RegisterPage = () => {
  const navigate = useNavigate();
  const { register } = useAuth();

  const [formData, setFormData] = useState({
    username: '',
    email: '',
    password: '',
    password_confirm: '',
  });

  const [errors, setErrors] = useState({});
  const [generalError, setGeneralError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
    if (errors[e.target.name]) {
      setErrors({
        ...errors,
        [e.target.name]: '',
      });
    }
    setGeneralError('');
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setErrors({});
    setGeneralError('');

    if (formData.password !== formData.password_confirm) {
      setErrors({ password_confirm: ['Passwords do not match.'] });
      return;
    }

    setSubmitting(true);
    try {
      await register(formData);
      navigate('/login', {
        state: { message: 'Registration successful! Please log in with your credentials.' },
      });
    } catch (err) {
      if (err.response && err.response.data) {
        const data = err.response.data;
        if (typeof data === 'object' && !Array.isArray(data)) {
          setErrors(data);
        } else {
          setGeneralError('Registration failed. Please check your information.');
        }
      } else {
        setGeneralError('Network error or backend is not running.');
      }
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className='auth-container'>
      <div className='auth-card'>
        <div className='auth-header'>
          <h1 className='brand-title'>BudgetBuddy</h1>
          <p className='brand-subtitle'>Student Expense & Budget Management</p>
          <h2 className='auth-title'>Create Account</h2>
        </div>

        {generalError && <div className='alert alert-error'>{generalError}</div>}

        <form onSubmit={handleSubmit} className='auth-form'>
          <div className='form-group'>
            <label htmlFor='username'>Username</label>
            <input
              type='text'
              id='username'
              name='username'
              value={formData.username}
              onChange={handleChange}
              placeholder='Enter your username'
              required
            />
            {errors.username && <span className='field-error'>{errors.username}</span>}
          </div>

          <div className='form-group'>
            <label htmlFor='email'>Email Address</label>
            <input
              type='email'
              id='email'
              name='email'
              value={formData.email}
              onChange={handleChange}
              placeholder='student@college.edu'
              required
            />
            {errors.email && <span className='field-error'>{errors.email}</span>}
          </div>

          <div className='form-group'>
            <label htmlFor='password'>Password</label>
            <input
              type='password'
              id='password'
              name='password'
              value={formData.password}
              onChange={handleChange}
              placeholder='Minimum 6 characters'
              required
            />
            {errors.password && <span className='field-error'>{errors.password}</span>}
          </div>

          <div className='form-group'>
            <label htmlFor='password_confirm'>Confirm Password</label>
            <input
              type='password'
              id='password_confirm'
              name='password_confirm'
              value={formData.password_confirm}
              onChange={handleChange}
              placeholder='Repeat your password'
              required
            />
            {errors.password_confirm && (
              <span className='field-error'>{errors.password_confirm}</span>
            )}
          </div>

          <button type='submit' className='btn btn-primary' disabled={submitting}>
            {submitting ? 'Registering...' : 'Register'}
          </button>
        </form>

        <div className='auth-footer'>
          Already have an account? <Link to='/login' className='auth-link'>Log in</Link>
        </div>
      </div>
    </div>
  );
};

export default RegisterPage;
