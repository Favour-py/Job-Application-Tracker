import { useState } from "react";
import { API_URL } from "./config";
import toast from "react-hot-toast";

const ForgotPassword = () => {
    const [email, setEmail] = useState("");
    const [sending, setSending] = useState(false);

    const handleSubmit = async (e) => {
        e.preventDefault();

        const cleanEmail = email.trim();
        if (!cleanEmail) {
            toast.error("Please enter your email address.");
            return;
        }

        setSending(true);

        try {
            const response = await fetch(`${API_URL}/api/password-reset/`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ email: cleanEmail })
            });

            const data = await response.json().catch(() => ({}));

            if (!response.ok) {
                const serverMessage = data?.email
                    ? (Array.isArray(data.email) ? data.email.join(" ") : data.email)
                    : data?.error || data?.detail;

                throw new Error(serverMessage || "Unable to send the reset link. Please try again.");
            }

            toast.success(data.message || "If that email exists, a reset link has been sent.");
            setEmail("");
        } catch (error) {
            if (error.message === "Failed to fetch") {
                toast.error("Could not reach the server. Please check your connection and try again.");
            } else {
                toast.error(error.message || "Unable to send the reset link. Please try again.");
            }
        } finally {
            setSending(false);
        }
    };

    return (
        <div className="login-container">
            <h2>Forgot Password</h2>
            <form onSubmit={handleSubmit}>
                <input
                    type="email"
                    required
                    placeholder="Enter your email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    disabled={sending}
                />
                <button type="submit" disabled={sending}>
                    {sending ? "Sending..." : "Send Reset Link"}
                </button>
            </form>
        </div>
    );
};

export default ForgotPassword;
