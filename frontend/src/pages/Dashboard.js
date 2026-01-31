import React, { useState, useEffect } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { Button } from '../components/ui/button';
import { toast } from 'sonner';
import { Calendar, Download, LogOut } from 'lucide-react';
import api from '../api';

export default function Dashboard() {
  const navigate = useNavigate();
  const { user, logout } = useAuth();
  const [appointments, setAppointments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [calendarToken, setCalendarToken] = useState('');

  useEffect(() => {
    if (!user) {
      navigate('/auth');
      return;
    }
    if (user.role === 'admin') {
      navigate('/admin');
      return;
    }
    fetchAppointments();
    fetchCalendarToken();
  }, [user]);

  const fetchAppointments = async () => {
    try {
      const response = await api.get('/appointments/my');
      setAppointments(response.data);
    } catch (error) {
      toast.error('Failed to load appointments');
    } finally {
      setLoading(false);
    }
  };

  const fetchCalendarToken = async () => {
    try {
      const response = await api.get('/calendar/ics/token');
      setCalendarToken(response.data.token);
    } catch (error) {
      console.error('Failed to fetch calendar token');
    }
  };

  const handleCancelAppointment = async (id) => {
    if (!window.confirm('Are you sure you want to cancel this appointment?')) return;
    
    try {
      await api.patch(`/appointments/${id}/cancel`, { reason: 'Customer requested cancellation' });
      toast.success('Appointment cancelled');
      fetchAppointments();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to cancel');
    }
  };

  const handleDownloadICS = async (id) => {
    try {
      const response = await api.get(`/appointments/${id}/ics`, {
        responseType: 'blob'
      });
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `appointment-${id}.ics`);
      document.body.appendChild(link);
      link.click();
      link.remove();
    } catch (error) {
      toast.error('Failed to download calendar file');
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'approved': return 'bg-green-100 text-green-800';
      case 'pending': return 'bg-yellow-100 text-yellow-800';
      case 'rejected': return 'bg-red-100 text-red-800';
      case 'cancelled': return 'bg-gray-100 text-gray-800';
      case 'completed': return 'bg-blue-100 text-blue-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const handleLogout = () => {
    logout();
    navigate('/');
  };

  const calendarFeedUrl = calendarToken ? 
    `${process.env.REACT_APP_BACKEND_URL}/api/calendar/ics/feed?token=${calendarToken}` : '';

  return (
    <div className="min-h-screen bg-background" data-testid="customer-dashboard">
      {/* Header */}
      <nav className="border-b border-border bg-white">
        <div className="px-6 md:px-12 lg:px-24 py-4 flex justify-between items-center">
          <div>
            <h1 className="text-2xl font-heading font-light">Dashboard</h1>
            <p className="text-sm text-muted-foreground">Welcome, {user?.name}</p>
          </div>
          <div className="flex gap-4">
            <Link to="/book">
              <Button className="bg-accent text-white h-10" data-testid="new-appointment-btn">
                New Appointment
              </Button>
            </Link>
            <Button onClick={handleLogout} variant="outline" className="h-10" data-testid="logout-btn">
              <LogOut className="w-4 h-4 mr-2" /> Logout
            </Button>
          </div>
        </div>
      </nav>

      <div className="px-6 md:px-12 lg:px-24 py-12">
        {/* Calendar Subscription */}
        {calendarToken && (
          <div className="bg-white border border-border p-6 rounded-sm mb-8" data-testid="calendar-subscription">
            <h2 className="text-xl font-heading mb-4">Calendar Subscription</h2>
            <p className="text-sm text-muted-foreground mb-4">
              Subscribe to your appointments calendar. Updates automatically.
            </p>
            <div className="flex gap-2">
              <Input
                value={calendarFeedUrl}
                readOnly
                className="flex-1 text-sm"
                data-testid="calendar-feed-url"
              />
              <Button
                onClick={() => {
                  navigator.clipboard.writeText(calendarFeedUrl);
                  toast.success('Calendar URL copied!');
                }}
                variant="outline"
                data-testid="copy-calendar-url-btn"
              >
                Copy URL
              </Button>
            </div>
            <p className="text-xs text-muted-foreground mt-2">
              Add this URL to your calendar app (Apple Calendar, Google Calendar, etc.)
            </p>
          </div>
        )}

        {/* Appointments */}
        <div data-testid="appointments-list">
          <h2 className="text-3xl font-heading font-normal mb-6">Your Appointments</h2>
          
          {loading ? (
            <div className="text-center py-12">Loading...</div>
          ) : appointments.length === 0 ? (
            <div className="text-center py-12 bg-white border border-border rounded-sm">
              <Calendar className="w-12 h-12 mx-auto mb-4 text-muted-foreground" strokeWidth={1.5} />
              <p className="text-muted-foreground mb-4">No appointments yet</p>
              <Link to="/book">
                <Button data-testid="book-first-appointment-btn">Book Your First Appointment</Button>
              </Link>
            </div>
          ) : (
            <div className="space-y-4">
              {appointments.map((appt) => (
                <div
                  key={appt.id}
                  className="bg-white border border-border p-6 rounded-sm"
                  data-testid={`appointment-${appt.id}`}
                >
                  <div className="flex justify-between items-start mb-4">
                    <div>
                      <h3 className="text-xl font-heading mb-2">{appt.serviceName}</h3>
                      <p className="text-sm text-muted-foreground">
                        with {appt.staffName || 'Staff TBD'}
                      </p>
                    </div>
                    <span
                      className={`px-3 py-1 rounded-full text-xs font-medium ${getStatusColor(appt.status)}`}
                      data-testid={`appointment-status-${appt.id}`}
                    >
                      {appt.status}
                    </span>
                  </div>
                  <div className="grid grid-cols-2 gap-4 text-sm mb-4">
                    <div>
                      <span className="text-muted-foreground">Date:</span>
                      <p className="font-medium">
                        {new Date(appt.startDateTime).toLocaleDateString()}
                      </p>
                    </div>
                    <div>
                      <span className="text-muted-foreground">Time:</span>
                      <p className="font-medium">
                        {new Date(appt.startDateTime).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                      </p>
                    </div>
                    <div>
                      <span className="text-muted-foreground">Duration:</span>
                      <p className="font-medium">{appt.durationSnapshot} min</p>
                    </div>
                    <div>
                      <span className="text-muted-foreground">Price:</span>
                      <p className="font-medium text-accent">${appt.priceSnapshot}</p>
                    </div>
                  </div>
                  <div className="flex gap-2">
                    <Button
                      onClick={() => handleDownloadICS(appt.id)}
                      variant="outline"
                      size="sm"
                      data-testid={`download-ics-${appt.id}`}
                    >
                      <Download className="w-4 h-4 mr-2" /> Download ICS
                    </Button>
                    {appt.status === 'pending' || appt.status === 'approved' ? (
                      <Button
                        onClick={() => handleCancelAppointment(appt.id)}
                        variant="outline"
                        size="sm"
                        data-testid={`cancel-appointment-${appt.id}`}
                      >
                        Cancel
                      </Button>
                    ) : null}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
