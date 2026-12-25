
import React, {
  createContext,
  useContext,
  useState
} from "react";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [token, setToken] = useState(
    () => localStorage.getItem("krikbuzz_token")
  );

  const [user, setUser] = useState(() => {
    const savedUser = localStorage.getItem("krikbuzz_user");
    return savedUser ? JSON.parse(savedUser) : null;
  });

  function login(data) {
    localStorage.setItem("krikbuzz_token", data.token);
    localStorage.setItem(
      "krikbuzz_user",
      JSON.stringify(data.user)
    );

    setToken(data.token);
    setUser(data.user);
  }

  function logout() {
    localStorage.removeItem("krikbuzz_token");
    localStorage.removeItem("krikbuzz_user");

    setToken(null);
    setUser(null);
  }

  return (
    <AuthContext.Provider
      value={{ token, user, login, logout }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
