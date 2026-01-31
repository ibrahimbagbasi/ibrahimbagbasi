import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../components/ui/tabs';
import { toast } from 'sonner';
import {  LogOut, Calendar, Users, Package, Clock, Settings, Gift } from 'lucide-react';
// Commented out FullCalendar for MVP - can be re-enabled after CSS fix
// import FullCalendar from '@fullcalendar/react';
// import timeGridPlugin from '@fullcalendar/timegrid';
// import interactionPlugin from '@fullcalendar/interaction';
import api from '../api';

export default function AdminPanel() {
  const navigate = useNavigate();
  const { user, logout } = useAuth();
  const [appointments, setAppointments] = useState([]);
  const [services, setServices] = useState([]);
  const [staff, setStaff] = useState([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!user) {
      navigate('/auth');
      return;
    }
    if (user.role !== 'admin') {
      navigate('/dashboard');
      return;
    }
    fetchData();
  }, [user]);

  const fetchData = async () => {
    try {
      const [apptsRes, servicesRes, staffRes] = await Promise.all([
        api.get('/admin/appointments'),
        api.get('/admin/services'),
        api.get('/admin/staff'),
      ]);
      setAppointments(apptsRes.data);
      setServices(servicesRes.data);
      setStaff(staffRes.data);
    } catch (error) {
      toast.error('Failed to load data');
    }
  };

  const handleApprove = async (id) => {
    try {
      await api.patch(`/admin/appointments/${id}/approve`, { noteAdmin: 'Approved by admin' });
      toast.success('Appointment approved');
      fetchData();
    } catch (error) {
      toast.error('Failed to approve');
    }
  };

  const handleReject = async (id) => {
    const reason = prompt('Reason for rejection:');
    if (!reason) return;
    
    try {
      await api.patch(`/admin/appointments/${id}/reject`, { reason });
      toast.success('Appointment rejected');
      fetchData();
    } catch (error) {
      toast.error('Failed to reject');
    }
  };

  const handleComplete = async (id) => {
    try {
      await api.patch(`/admin/appointments/${id}/complete`);
      toast.success('Appointment marked as completed');
      fetchData();
    } catch (error) {
      toast.error('Failed to mark as complete');
    }
  };

  const handleEventDrop = async (info) => {
    const appointment = appointments.find(a => a.id === info.event.id);
    if (!appointment) return;

    try {
      await api.patch(`/admin/appointments/${info.event.id}/reschedule`, {
        newStartDateTime: info.event.start.toISOString(),
        adminNote: 'Rescheduled via drag-and-drop'
      });
      toast.success('Appointment rescheduled');
      fetchData();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to reschedule');
      info.revert();
    }
  };

  const calendarEvents = appointments
    .filter(a => a.status === 'approved' || a.status === 'pending')
    .map(a => ({
      id: a.id,
      title: `${a.serviceName} - ${a.customerName}`,
      start: a.startDateTime,
      end: a.endDateTime,
      backgroundColor: a.status === 'approved' ? '#10B981' : '#F59E0B',
      borderColor: a.status === 'approved' ? '#10B981' : '#F59E0B',
    }));

  const handleLogout = () => {
    logout();
    navigate('/');
  };

  const upcomingAppointments = appointments
    .filter(a => new Date(a.startDateTime) > new Date() && (a.status === 'pending' || a.status === 'approved'))
    .sort((a, b) => new Date(a.startDateTime) - new Date(b.startDateTime))
    .slice(0, 5);

  return (
    <div className="min-h-screen bg-secondary/20" data-testid="admin-panel">
      {/* Sidebar */}
      <div className="fixed left-0 top-0 w-64 h-screen bg-white border-r border-border p-6">
        <h1 className="text-2xl font-heading mb-8">Admin Panel</h1>
        <nav className="space-y-2">
          <a href="#dashboard" className="flex items-center gap-3 px-4 py-2 text-sm hover:bg-secondary rounded">
            <Calendar className="w-4 h-4" /> Dashboard
          </a>
          <a href="#appointments" className="flex items-center gap-3 px-4 py-2 text-sm hover:bg-secondary rounded">
            <Clock className="w-4 h-4" /> Appointments
          </a>
          <a href="#services" className="flex items-center gap-3 px-4 py-2 text-sm hover:bg-secondary rounded">
            <Package className="w-4 h-4" /> Services
          </a>
          <a href="#staff" className="flex items-center gap-3 px-4 py-2 text-sm hover:bg-secondary rounded">
            <Users className="w-4 h-4" /> Staff
          </a>
        </nav>
        <div className="absolute bottom-6 left-6 right-6">
          <Button onClick={handleLogout} variant="outline" className="w-full" data-testid="admin-logout-btn">
            <LogOut className="w-4 h-4 mr-2" /> Logout
          </Button>
        </div>
      </div>

      {/* Main Content */}
      <div className="ml-64 p-8">
        <Tabs defaultValue="dashboard">
          <TabsList className="mb-6">
            <TabsTrigger value="dashboard" data-testid="dashboard-tab">Dashboard</TabsTrigger>
            <TabsTrigger value="calendar" data-testid="calendar-tab">Calendar</TabsTrigger>
            <TabsTrigger value="appointments" data-testid="appointments-tab">Appointments</TabsTrigger>
            <TabsTrigger value="services" data-testid="services-tab">Services</TabsTrigger>
            <TabsTrigger value="staff" data-testid="staff-tab">Staff</TabsTrigger>
          </TabsList>

          {/* Dashboard */}
          <TabsContent value="dashboard">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
              <div className="bg-white p-6 rounded-sm border border-border">
                <h3 className="text-sm text-muted-foreground mb-2">Total Appointments</h3>
                <p className="text-3xl font-heading">{appointments.length}</p>
              </div>
              <div className="bg-white p-6 rounded-sm border border-border">
                <h3 className="text-sm text-muted-foreground mb-2">Pending Approval</h3>
                <p className="text-3xl font-heading text-yellow-600">
                  {appointments.filter(a => a.status === 'pending').length}
                </p>
              </div>
              <div className="bg-white p-6 rounded-sm border border-border">
                <h3 className="text-sm text-muted-foreground mb-2">Active Staff</h3>
                <p className="text-3xl font-heading">{staff.filter(s => s.isActive).length}</p>
              </div>
            </div>

            <div className="bg-white p-6 rounded-sm border border-border">
              <h2 className="text-2xl font-heading mb-4">Upcoming Appointments</h2>
              <div className="space-y-3">
                {upcomingAppointments.map(appt => (
                  <div key={appt.id} className="flex justify-between items-center p-4 bg-secondary/30 rounded">
                    <div>
                      <p className="font-medium">{appt.customerName} - {appt.serviceName}</p>
                      <p className="text-sm text-muted-foreground">
                        {new Date(appt.startDateTime).toLocaleString()}
                      </p>
                    </div>
                    <div className="flex gap-2">
                      {appt.status === 'pending' && (
                        <>
                          <Button size="sm" onClick={() => handleApprove(appt.id)} data-testid={`approve-${appt.id}`}>
                            Approve
                          </Button>
                          <Button size="sm" variant="outline" onClick={() => handleReject(appt.id)} data-testid={`reject-${appt.id}`}>
                            Reject
                          </Button>
                        </>
                      )}
                      {appt.status === 'approved' && (
                        <Button size="sm" onClick={() => handleComplete(appt.id)} data-testid={`complete-${appt.id}`}>
                          Complete
                        </Button>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </TabsContent>

          {/* Calendar */}
          <TabsContent value="calendar">
            <div className="bg-white p-6 rounded-sm border border-border" data-testid="admin-calendar">
              <h2 className="text-2xl font-heading mb-4">Weekly Calendar</h2>
              <p className="text-muted-foreground mb-4">
                Drag-and-drop calendar view available in full version. 
                For now, use the appointments list to manage bookings.
              </p>
              {/* FullCalendar temporarily disabled for CSS import issues */}
              {/* <FullCalendar
                plugins={[timeGridPlugin, interactionPlugin]}
                initialView="timeGridWeek"
                headerToolbar={{
                  left: 'prev,next today',
                  center: 'title',
                  right: 'timeGridWeek,timeGridDay'
                }}
                events={calendarEvents}
                editable={true}
                eventDrop={handleEventDrop}
                slotMinTime="08:00:00"
                slotMaxTime="20:00:00"
                height="auto"
              /> */}
            </div>
          </TabsContent>

          {/* Appointments List */}
          <TabsContent value="appointments">
            <div className="bg-white p-6 rounded-sm border border-border">
              <h2 className="text-2xl font-heading mb-4">All Appointments</h2>
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead>
                    <tr className="border-b border-border">
                      <th className="text-left p-3 text-sm font-medium">Customer</th>
                      <th className="text-left p-3 text-sm font-medium">Service</th>
                      <th className="text-left p-3 text-sm font-medium">Date/Time</th>
                      <th className="text-left p-3 text-sm font-medium">Status</th>
                      <th className="text-left p-3 text-sm font-medium">Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {appointments.map(appt => (
                      <tr key={appt.id} className="border-b border-border">
                        <td className="p-3 text-sm">{appt.customerName}</td>
                        <td className="p-3 text-sm">{appt.serviceName}</td>
                        <td className="p-3 text-sm">{new Date(appt.startDateTime).toLocaleString()}</td>
                        <td className="p-3 text-sm">
                          <span className={`px-2 py-1 rounded text-xs ${
                            appt.status === 'approved' ? 'bg-green-100 text-green-800' :
                            appt.status === 'pending' ? 'bg-yellow-100 text-yellow-800' :
                            'bg-gray-100 text-gray-800'
                          }`}>
                            {appt.status}
                          </span>
                        </td>
                        <td className="p-3 text-sm">
                          <div className="flex gap-2">
                            {appt.status === 'pending' && (
                              <>
                                <Button size="sm" onClick={() => handleApprove(appt.id)}>Approve</Button>
                                <Button size="sm" variant="outline" onClick={() => handleReject(appt.id)}>Reject</Button>
                              </>
                            )}
                            {appt.status === 'approved' && (
                              <Button size="sm" onClick={() => handleComplete(appt.id)}>Complete</Button>
                            )}
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </TabsContent>

          {/* Services */}
          <TabsContent value="services">
            <div className="bg-white p-6 rounded-sm border border-border">
              <div className="flex justify-between items-center mb-4">
                <h2 className="text-2xl font-heading">Services</h2>
                <Button data-testid="add-service-btn">Add Service</Button>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {services.map(service => (
                  <div key={service.id} className="p-4 border border-border rounded" data-testid={`service-item-${service.id}`}>
                    <h3 className="font-heading text-lg mb-2">{service.name}</h3>
                    <p className="text-sm text-muted-foreground mb-2">{service.description}</p>
                    <div className="flex gap-4 text-sm">
                      <span>{service.durationMin} min</span>
                      <span className="text-accent">${service.price}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </TabsContent>

          {/* Staff */}
          <TabsContent value="staff">
            <div className="bg-white p-6 rounded-sm border border-border">
              <div className="flex justify-between items-center mb-4">
                <h2 className="text-2xl font-heading">Staff Members</h2>
                <Button data-testid="add-staff-btn">Add Staff</Button>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {staff.map(member => (
                  <div key={member.id} className="p-4 border border-border rounded" data-testid={`staff-item-${member.id}`}>
                    <h3 className="font-heading text-lg mb-2">{member.displayName}</h3>
                    <p className="text-sm text-muted-foreground">
                      {member.specialties.length} specialties
                    </p>
                  </div>
                ))}
              </div>
            </div>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
}
