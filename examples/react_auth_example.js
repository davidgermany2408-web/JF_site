// Пример React клиента с правильной архитектурой безопасности

import { useState, useEffect, createContext, useContext } from 'react';

// Контекст аутентификации
const AuthContext = createContext();

export function AuthProvider({ children }) {
  const [auth, setAuth] = useState({
    user: null,
    accessToken: null,
    expiresAt: null,
  });
  const [loading, setLoading] = useState(true);

  // Проверка активной сессии при загрузке
  useEffect(() => {
    checkAuth();
  }, []);

  // Автоматическое обновление токена перед истечением
  useEffect(() => {
    if (!auth.expiresAt) return;

    const timeUntilExpiry = new Date(auth.expiresAt).getTime() - Date.now();
    const refreshTime = timeUntilExpiry - 60000; // Обновляем за 1 минуту до истечения

    if (refreshTime > 0) {
      const timer = setTimeout(() => {
        refreshAccessToken();
      }, refreshTime);

      return () => clearTimeout(timer);
    }
  }, [auth.expiresAt]);

  const checkAuth = async () => {
    try {
      // Cookies отправляются автоматически с credentials: 'include'
      const res = await fetch('/api/v1/auth/session', {
        credentials: 'include',
      });

      if (res.ok) {
        const data = await res.json();
        setAuth({
          user: data.user,
          accessToken: data.accessToken,
          expiresAt: data.expiresAt,
        });
      } else {
        setAuth({ user: null, accessToken: null, expiresAt: null });
      }
    } catch (error) {
      console.error('Auth check failed:', error);
      setAuth({ user: null, accessToken: null, expiresAt: null });
    } finally {
      setLoading(false);
    }
  };

  const login = async (email, password) => {
    try {
      const res = await fetch('/api/v1/auth/login', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        credentials: 'include', // Важно для cookies
        body: JSON.stringify({ email, password }),
      });

      if (res.ok) {
        const data = await res.json();
        setAuth({
          user: data.user,
          accessToken: data.accessToken,
          expiresAt: data.expiresAt,
        });
        return { success: true };
      } else {
        const error = await res.json();
        return { success: false, error: error.detail };
      }
    } catch (error) {
      return { success: false, error: error.message };
    }
  };

  const register = async (email, password, name) => {
    try {
      const res = await fetch('/api/v1/auth/register', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        credentials: 'include',
        body: JSON.stringify({ email, password, name }),
      });

      if (res.ok) {
        const data = await res.json();
        setAuth({
          user: data.user,
          accessToken: data.accessToken,
          expiresAt: data.expiresAt,
        });
        return { success: true };
      } else {
        const error = await res.json();
        return { success: false, error: error.detail };
      }
    } catch (error) {
      return { success: false, error: error.message };
    }
  };

  const refreshAccessToken = async () => {
    // Если есть refresh token, используем его
    // Иначе пробуем получить новый через /auth/session
    try {
      const res = await fetch('/api/v1/auth/session', {
        credentials: 'include',
      });

      if (res.ok) {
        const data = await res.json();
        setAuth((prev) => ({
          ...prev,
          accessToken: data.accessToken,
          expiresAt: data.expiresAt,
        }));
      }
    } catch (error) {
      console.error('Token refresh failed:', error);
      // Если не удалось обновить, разлогиниваем
      logout();
    }
  };

  const logout = async () => {
    try {
      await fetch('/api/v1/auth/logout', {
        method: 'POST',
        credentials: 'include',
      });
    } catch (error) {
      console.error('Logout failed:', error);
    } finally {
      setAuth({ user: null, accessToken: null, expiresAt: null });
    }
  };

  const logoutAll = async () => {
    try {
      await fetch('/api/v1/auth/logout-all', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${auth.accessToken}`,
        },
        credentials: 'include',
      });
    } catch (error) {
      console.error('Logout all failed:', error);
    } finally {
      setAuth({ user: null, accessToken: null, expiresAt: null });
    }
  };

  // Функция для API запросов с автоматической подстановкой токена
  const apiRequest = async (url, options = {}) => {
    const headers = {
      'Content-Type': 'application/json',
      ...options.headers,
    };

    if (auth.accessToken) {
      headers['Authorization'] = `Bearer ${auth.accessToken}`;
    }

    const res = await fetch(url, {
      ...options,
      headers,
      credentials: 'include',
    });

    // Если токен истек, пробуем обновить
    if (res.status === 401 && auth.accessToken) {
      await refreshAccessToken();
      // Повторяем запрос с новым токеном
      if (auth.accessToken) {
        headers['Authorization'] = `Bearer ${auth.accessToken}`;
        return fetch(url, {
          ...options,
          headers,
          credentials: 'include',
        });
      }
    }

    return res;
  };

  const value = {
    ...auth,
    loading,
    login,
    register,
    logout,
    logoutAll,
    refreshAccessToken,
    apiRequest,
    isAuthenticated: !!auth.user,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider');
  }
  return context;
}

// Пример использования в компоненте
export function LoginPage() {
  const { login, isAuthenticated } = useAuth();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    const result = await login(email, password);
    if (result.success) {
      // Перенаправление на главную страницу
    } else {
      alert(result.error);
    }
  };

  if (isAuthenticated) {
    return <div>Already logged in</div>;
  }

  return (
    <form onSubmit={handleSubmit}>
      <input
        type="email"
        value={email}
        onChange={(e) => setEmail(e.target.value)}
        placeholder="Email"
      />
      <input
        type="password"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
        placeholder="Password"
      />
      <button type="submit">Login</button>
    </form>
  );
}

// Пример защищенного компонента
export function ProtectedComponent() {
  const { user, apiRequest, isAuthenticated } = useAuth();

  useEffect(() => {
    if (isAuthenticated) {
      // Делаем API запрос
      apiRequest('/api/v1/auth/me')
        .then((res) => res.json())
        .then((data) => console.log('User data:', data));
    }
  }, [isAuthenticated]);

  if (!isAuthenticated) {
    return <div>Please login</div>;
  }

  return <div>Welcome, {user.name}!</div>;
}


