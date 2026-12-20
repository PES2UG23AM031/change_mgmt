import React from "react";
import { render, screen, fireEvent } from "@testing-library/react";
import { vi, test, expect } from "vitest";
import { AuthContext } from "../auth/AuthContext";
import LoginPage from "../components/LoginPage";

test("renders login form and validates invalid email input", () => {
  const mockLogin = vi.fn();
  render(
    <AuthContext.Provider value={{ login: mockLogin, user: null, loading: false }}>
      <LoginPage />
    </AuthContext.Provider>
  );

  expect(screen.getByText(/Change Management Login/i)).toBeInTheDocument();

  fireEvent.change(screen.getByLabelText(/Email/i), {
    target: { value: "not-an-email" },
  });
  fireEvent.change(screen.getByLabelText(/Password/i), {
    target: { value: "User@123$" },
  });
  fireEvent.click(screen.getByRole("button", { name: /Login/i }));

  expect(screen.getByText(/Enter a valid email/i)).toBeInTheDocument();
  expect(mockLogin).not.toHaveBeenCalled();
});
