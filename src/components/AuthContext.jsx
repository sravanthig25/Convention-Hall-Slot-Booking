import React, { createContext, useState, useContext, useEffect } from "react";

const AuthContext = createContext();

export const AuthProvider = ({ children }) => {
  const [currentUser, setCurrentUser] = useState(null);
  const [users, setUsers] = useState(() => {
    // Load users from localStorage on initialization
    const savedUsers = localStorage.getItem('conventionHallUsers');
    return savedUsers ? JSON.parse(savedUsers) : [];
  });

  // Save users to localStorage whenever users state changes
  useEffect(() => {
    localStorage.setItem('conventionHallUsers', JSON.stringify(users));
  }, [users]);

  const register = (userData) => {
    const { name, email, password, role } = userData;
    
    // Check if user with this email already exists
    const existingUser = users.find(user => user.email === email);
    if (existingUser) {
      throw new Error('User with this email already exists');
    }

    // Create new user
    const newUser = {
      id: Date.now().toString(),
      name,
      email,
      password, // In a real app, this should be hashed
      role: role === "admin" ? "owner" : "user",
      createdAt: new Date().toISOString()
    };

    setUsers(prevUsers => [...prevUsers, newUser]);
    return newUser;
  };

  const login = (email, password) => {
    const user = users.find(u => u.email === email && u.password === password);
    if (!user) {
      throw new Error('Invalid email or password');
    }
    
    // Don't store password in currentUser state
    const { password: _, ...userWithoutPassword } = user;
    setCurrentUser(userWithoutPassword);
    return userWithoutPassword;
  };

  const logout = () => {
    setCurrentUser(null);
  };

  const resetPassword = (email, newPassword) => {
    const userIndex = users.findIndex(u => u.email === email);
    if (userIndex === -1) {
      throw new Error('User with this email does not exist');
    }

    const updatedUsers = [...users];
    updatedUsers[userIndex] = {
      ...updatedUsers[userIndex],
      password: newPassword,
      updatedAt: new Date().toISOString()
    };
    setUsers(updatedUsers);
  };

  const checkEmailExists = (email) => {
    return users.some(user => user.email === email);
  };

  const updateProfile = (userId, updates) => {
    const userIndex = users.findIndex(u => u.id === userId);
    if (userIndex === -1) {
      throw new Error('User not found');
    }

    const updatedUsers = [...users];
    updatedUsers[userIndex] = {
      ...updatedUsers[userIndex],
      ...updates,
      updatedAt: new Date().toISOString()
    };
    setUsers(updatedUsers);

    // Update current user if it's the same user
    if (currentUser && currentUser.id === userId) {
      const { password: _, ...userWithoutPassword } = updatedUsers[userIndex];
      setCurrentUser(userWithoutPassword);
    }
  };

  const changePassword = (userId, currentPassword, newPassword) => {
    const userIndex = users.findIndex(u => u.id === userId);
    if (userIndex === -1) {
      throw new Error('User not found');
    }

    const user = users[userIndex];
    if (user.password !== currentPassword) {
      throw new Error('Current password is incorrect');
    }

    if (newPassword.length < 6) {
      throw new Error('New password must be at least 6 characters long');
    }

    const updatedUsers = [...users];
    updatedUsers[userIndex] = {
      ...updatedUsers[userIndex],
      password: newPassword,
      updatedAt: new Date().toISOString()
    };
    setUsers(updatedUsers);
  };

  return (
    <AuthContext.Provider value={{ 
      currentUser, 
      users,
      login, 
      logout, 
      register,
      resetPassword,
      checkEmailExists,
      updateProfile,
      changePassword
    }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => useContext(AuthContext);
