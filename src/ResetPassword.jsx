import { useState } from "react";
import { useNavigate, useLocation } from "react-router-dom";
import { API_URL } from "./config";
import toast from "react-hot-toast";

const ResetPassword = () => {
    const location = useLocation();
    const navigate = useNavigate();

    const params = new URLSearchParams(location.search);
    const uid = params.get("uid") || params.get("ui");
    const token = params.get("token");

    const [password, setPassword] = useState("");
    const [passwordConfirm, setPasswordConfirm] = useState("");
    const [updating, setUpdating] = useState(false);

    const handleSubmit = async (e) => {
        e.preventDefault();

        if (password !== passwordConfirm) {
            toast.error("Passwords do not match.");
            return;
        }

        setUpdating(true);

        try {
            const response = await fetch(`${API_URL}/api/password-reset-confirm/`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    uid,
                    token,
                    password,
                    new_password: passwordConfirm
                })
            });

            const data = await response.json().catch(() => ({}));

            if (!response.ok) {
                const serverError = data?.password || data?.error || data?.detail;
                throw new Error(
                    Array.isArray(serverError)
                        ? serverError.join(" ")
                        : serverError || "Reset failed. Please try again."
                );
            }

            toast.success(data.message || "Password reset successful.");
            setPassword("");
            setPasswordConfirm("");
            setTimeout(() => navigate("/Login"), 1500);
        } catch (error) {
            if (error.message === "Failed to fetch") {
                toast.error("Could not reach the server. Please try again.");
            } else {
                toast.error(error.message || "Reset failed. Please try again.");
            }
        } finally {
            setUpdating(false);
        }
    };

    return (
        <div className="login-container">
            <h2>Reset Password</h2>
            <form onSubmit={handleSubmit}>
                <input
                    type="password"
                    required
                    disabled={updating}
                    placeholder="New password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                />
                <input
                    type="password"
                    required
                    disabled={updating}
                    placeholder="Confirm new password"
                    value={passwordConfirm}
                    onChange={(e) => setPasswordConfirm(e.target.value)}
                />
                <button type="submit" disabled={!uid || !token || updating}>
                    {updating ? "Updating..." : "Update Password"}
                </button>
            </form>
            {(!uid || !token) && (
                <p className="error">Invalid or missing reset link. Please request a new one.</p>
            )}
        </div>
    );
};

export default ResetPassword;
