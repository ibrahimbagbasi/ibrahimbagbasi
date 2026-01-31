import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../components/ui/tabs';
import { toast } from 'sonner';
import api from '../api';

export default function Auth() {
  const navigate = useNavigate();
  const { login, register, loginWithOTP } = useAuth();
  const [loading, setLoading] = useState(false);

  // Email/Password form
  const [emailForm, setEmailForm] = useState({
    name: '',
    email: '',
    password: '',
  });

  // Phone OTP form
  const [phoneForm, setPhoneForm] = useState({
    phone: '',
    code: '',
  });
  const [otpSent, setOtpSent] = useState(false);

  const handleEmailLogin = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      await login({ email: emailForm.email, password: emailForm.password });
      toast.success('Login successful!');
      navigate('/dashboard');
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Login failed');
    } finally {
      setLoading(false);
    }
  };

  const handleEmailRegister = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      await register(emailForm);
      toast.success('Registration successful!');
      navigate('/dashboard');
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Registration failed');
    } finally {
      setLoading(false);
    }
  };

  const handleSendOTP = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const response = await api.post('/auth/otp/request', { phone: phoneForm.phone });
      toast.success(response.data.message || 'OTP sent!');
      setOtpSent(true);
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to send OTP');
    } finally {
      setLoading(false);
    }
  };

  const handleVerifyOTP = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      await loginWithOTP(phoneForm.phone, phoneForm.code);
      toast.success('Login successful!');
      navigate('/dashboard');
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Invalid OTP');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-background flex items-center justify-center px-6">
      <div className="w-full max-w-md">
        <div className="text-center mb-8">
          <h1 className="text-5xl font-heading font-light tracking-tight mb-4">Welcome</h1>
          <p className="text-lg text-muted-foreground">Sign in to book your appointment</p>
        </div>

        <Tabs defaultValue="login" className="w-full">
          <TabsList className="grid w-full grid-cols-2 mb-8">
            <TabsTrigger value="login" data-testid="login-tab">Login</TabsTrigger>
            <TabsTrigger value="register" data-testid="register-tab">Register</TabsTrigger>
          </TabsList>

          <TabsContent value="login">
            <Tabs defaultValue="email" className="w-full">
              <TabsList className="grid w-full grid-cols-2 mb-6">
                <TabsTrigger value="email" data-testid="email-login-tab">Email</TabsTrigger>
                <TabsTrigger value="phone" data-testid="phone-login-tab">Phone</TabsTrigger>
              </TabsList>

              <TabsContent value="email">
                <form onSubmit={handleEmailLogin} className="space-y-4" data-testid="email-login-form">
                  <div>
                    <Label htmlFor="login-email">Email</Label>
                    <Input
                      id="login-email"
                      type="email"
                      value={emailForm.email}
                      onChange={(e) => setEmailForm({ ...emailForm, email: e.target.value })}
                      required
                      data-testid="login-email-input"
                      className="h-12 bg-transparent border-b border-input rounded-none px-0 focus-visible:ring-0 focus-visible:border-primary"
                    />
                  </div>
                  <div>
                    <Label htmlFor="login-password">Password</Label>
                    <Input
                      id="login-password"
                      type="password"
                      value={emailForm.password}
                      onChange={(e) => setEmailForm({ ...emailForm, password: e.target.value })}
                      required
                      data-testid="login-password-input"
                      className="h-12 bg-transparent border-b border-input rounded-none px-0 focus-visible:ring-0 focus-visible:border-primary"
                    />
                  </div>
                  <Button
                    type="submit"
                    disabled={loading}
                    className="w-full bg-primary text-primary-foreground hover:bg-primary/90 h-12 rounded-full text-sm uppercase tracking-widest"
                    data-testid="email-login-submit"
                  >
                    {loading ? 'Signing in...' : 'Sign In'}
                  </Button>
                </form>
              </TabsContent>

              <TabsContent value="phone">
                {!otpSent ? (
                  <form onSubmit={handleSendOTP} className="space-y-4" data-testid="phone-otp-form">
                    <div>
                      <Label htmlFor="phone">Phone Number</Label>
                      <Input
                        id="phone"
                        type="tel"
                        placeholder="+90..."
                        value={phoneForm.phone}
                        onChange={(e) => setPhoneForm({ ...phoneForm, phone: e.target.value })}
                        required
                        data-testid="phone-input"
                        className="h-12 bg-transparent border-b border-input rounded-none px-0 focus-visible:ring-0 focus-visible:border-primary"
                      />
                    </div>
                    <Button
                      type="submit"
                      disabled={loading}
                      className="w-full bg-primary text-primary-foreground hover:bg-primary/90 h-12 rounded-full text-sm uppercase tracking-widest"
                      data-testid="send-otp-btn"
                    >
                      {loading ? 'Sending...' : 'Send OTP'}
                    </Button>
                  </form>
                ) : (
                  <form onSubmit={handleVerifyOTP} className="space-y-4" data-testid="verify-otp-form">
                    <div>
                      <Label htmlFor="otp-code">Verification Code</Label>
                      <Input
                        id="otp-code"
                        type="text"
                        placeholder="6-digit code"
                        value={phoneForm.code}
                        onChange={(e) => setPhoneForm({ ...phoneForm, code: e.target.value })}
                        required
                        data-testid="otp-code-input"
                        className="h-12 bg-transparent border-b border-input rounded-none px-0 focus-visible:ring-0 focus-visible:border-primary"
                      />
                    </div>
                    <Button
                      type="submit"
                      disabled={loading}
                      className="w-full bg-primary text-primary-foreground hover:bg-primary/90 h-12 rounded-full text-sm uppercase tracking-widest"
                      data-testid="verify-otp-btn"
                    >
                      {loading ? 'Verifying...' : 'Verify & Sign In'}
                    </Button>
                    <Button
                      type="button"
                      variant="ghost"
                      onClick={() => setOtpSent(false)}
                      className="w-full"
                      data-testid="resend-otp-btn"
                    >
                      Resend OTP
                    </Button>
                  </form>
                )}
              </TabsContent>
            </Tabs>
          </TabsContent>

          <TabsContent value="register">
            <form onSubmit={handleEmailRegister} className="space-y-4" data-testid="register-form">
              <div>
                <Label htmlFor="register-name">Full Name</Label>
                <Input
                  id="register-name"
                  type="text"
                  value={emailForm.name}
                  onChange={(e) => setEmailForm({ ...emailForm, name: e.target.value })}
                  required
                  data-testid="register-name-input"
                  className="h-12 bg-transparent border-b border-input rounded-none px-0 focus-visible:ring-0 focus-visible:border-primary"
                />
              </div>
              <div>
                <Label htmlFor="register-email">Email</Label>
                <Input
                  id="register-email"
                  type="email"
                  value={emailForm.email}
                  onChange={(e) => setEmailForm({ ...emailForm, email: e.target.value })}
                  required
                  data-testid="register-email-input"
                  className="h-12 bg-transparent border-b border-input rounded-none px-0 focus-visible:ring-0 focus-visible:border-primary"
                />
              </div>
              <div>
                <Label htmlFor="register-password">Password</Label>
                <Input
                  id="register-password"
                  type="password"
                  value={emailForm.password}
                  onChange={(e) => setEmailForm({ ...emailForm, password: e.target.value })}
                  required
                  data-testid="register-password-input"
                  className="h-12 bg-transparent border-b border-input rounded-none px-0 focus-visible:ring-0 focus-visible:border-primary"
                />
              </div>
              <Button
                type="submit"
                disabled={loading}
                className="w-full bg-primary text-primary-foreground hover:bg-primary/90 h-12 rounded-full text-sm uppercase tracking-widest"
                data-testid="register-submit-btn"
              >
                {loading ? 'Creating account...' : 'Create Account'}
              </Button>
            </form>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
}
