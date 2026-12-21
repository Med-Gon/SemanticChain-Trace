import React, { useState, useEffect } from 'react'
import axios from 'axios'
import {
  BrowserRouter as Router,
  Routes,
  Route,
  Navigate,
  useNavigate,
  useLocation,
  Link
} from 'react-router-dom'
import {
  Users,
  Shield,
  Settings,
  LayoutDashboard,
  LogOut,
  Search,
  Plus,
  MoreVertical,
  ChevronRight,
  UserPlus,
  Lock,
  Link2,
  Globe,
  Bell,
  Mail,
  Loader2,
  ShieldCheck,
  Database,
  Camera,
  BrainCircuit,
  Zap,
  Activity,
  QrCode,
  X,
  Trash2,
  CheckCircle2,
  AlertCircle,
  ArrowLeft,
  Filter,
  Edit2,
  Eye,
  Check,
  Leaf,
  Factory,
  Truck,
  ClipboardCheck,
  Box,
  User as UserIcon,
  Layers,
  Sparkles,
  Fingerprint,
  KeyRound,
  Calendar,
  Download,
  Maximize2,
  FileCode,
  AlertTriangle
} from 'lucide-react'
import { motion, AnimatePresence } from 'framer-motion'
import ForceGraph2D from 'react-force-graph-2d'
import SparqlExplorer from './features/SparqlExplorer'
import KnowledgeGraphView from './features/KnowledgeGraph'
import AnomalyDashboard from './features/AnomalyDashboard'
import ConsumerView from './features/ConsumerView'

// Axios configuration for cookies
axios.defaults.withCredentials = true
const API_BASE_URL = 'http://localhost:8000/api/v1'

const getRoleIcon = (name) => {
  switch (name) {
    case 'Admin': return Shield
    case 'Producteur': return Leaf
    case 'Cooperative': return Factory
    case 'Exportateur': return Truck
    case 'Inspecteur': return ClipboardCheck
    case 'Consommateur': return QrCode
    default: return Box
  }
}

const getRoleColor = (name) => {
  switch (name) {
    case 'Admin': return 'bg-slate-100 text-slate-700'
    case 'Producteur': return 'bg-emerald-50 text-emerald-600'
    case 'Cooperative': return 'bg-blue-50 text-blue-600'
    case 'Exportateur': return 'bg-amber-50 text-amber-600'
    case 'Inspecteur': return 'bg-purple-50 text-purple-600'
    case 'Consommateur': return 'bg-strawberry-50 text-strawberry-600'
    default: return 'bg-slate-50 text-slate-600'
  }
}

const FullScreenModal = ({ title, onClose, children }) => (
  <motion.div
    initial={{ x: '100%' }}
    animate={{ x: 0 }}
    exit={{ x: '100%' }}
    transition={{ type: 'spring', damping: 30, stiffness: 300 }}
    className="fixed inset-0 z-[100] bg-white flex flex-col"
  >
    <header className="h-20 border-b border-slate-50 flex items-center justify-between px-12 bg-white sticky top-0 z-10">
      <div className="flex items-center gap-4">
        <button
          onClick={onClose}
          className="p-2 rounded-xl hover:bg-slate-50 text-slate-400 transition-colors"
        >
          <ArrowLeft className="w-6 h-6" />
        </button>
        <h3 className="text-xl font-bold font-['Outfit'] text-slate-900">{title}</h3>
      </div>
      <button
        onClick={onClose}
        className="px-6 py-2.5 rounded-xl border border-slate-100 text-slate-500 text-sm font-bold hover:bg-slate-50 transition-colors"
      >
        Quitter
      </button>
    </header>
    <div className="flex-1 overflow-y-auto p-12 md:p-20 bg-white">
      <div className="max-w-7xl mx-auto h-full">
        {children}
      </div>
    </div>
  </motion.div>
)

const LoginPage = ({ onLoginSuccess }) => {
  const [email, setEmail] = useState('admin@trace.com')
  const [password, setPassword] = useState('admin123')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const navigate = useNavigate()

  const handleLogin = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError(null)
    try {
      const res = await axios.post(`${API_BASE_URL}/auth/login`, { email, password })
      onLoginSuccess(res.data.user)
      navigate('/dashboard')
    } catch (err) {
      setError(err.response?.data?.detail || 'Erreur de connexion')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen w-full flex bg-white overflow-hidden">
      {/* Left Section - Ultra Premium Layout */}
      <div className="hidden lg:flex w-[45%] strawberry-gradient relative items-center justify-center p-24 overflow-hidden">
        {/* Animated Background Elements */}
        <motion.div
          animate={{ scale: [1, 1.1, 1], rotate: [0, 5, 0] }}
          transition={{ duration: 20, repeat: Infinity, ease: "linear" }}
          className="absolute top-[-20%] left-[-20%] w-[600px] h-[600px] rounded-full bg-white/10 blur-[100px]"
        />
        <motion.div
          animate={{ scale: [1, 1.2, 1], x: [0, 20, 0] }}
          transition={{ duration: 15, repeat: Infinity, ease: "easeInOut" }}
          className="absolute bottom-[-10%] right-[-10%] w-[500px] h-[500px] rounded-full bg-strawberry-400/20 blur-[80px]"
        />

        <div className="relative z-10 space-y-8 -translate-y-24">
          <div className="space-y-4">
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              className="inline-block px-4 py-1 rounded-full bg-white/10 border border-white/20 text-[11px] font-bold text-white uppercase tracking-[0.3em] backdrop-blur-md"
            >
              Intelligence Sémantique
            </motion.div>
            <motion.h2
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 }}
              className="text-7xl font-black font-['Outfit'] text-white leading-[0.9] tracking-tighter"
            >
              WELCOME <br />
              <span className="text-strawberry-200">BACK.</span>
            </motion.h2>
          </div>

          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.3 }}
            className="space-y-6 max-w-md"
          >
            <div className="h-px w-24 bg-white/30" />
            <p className="text-white/80 text-lg font-medium leading-relaxed">
              Gérez votre chaîne de traçabilité avec précision. Accédez à vos lots, validez les étapes et assurez la conformité GS1 Digital Link.
            </p>
          </motion.div>
        </div>

        {/* Floating Decorative Elements */}
        <div className="absolute bottom-12 left-12 flex gap-4">
          <div className="w-3 h-3 rounded-full bg-white/20" />
          <div className="w-3 h-3 rounded-full bg-white/40" />
          <div className="w-3 h-3 rounded-full bg-white/20" />
        </div>
      </div>

      {/* Right Section - Modern Refined Form */}
      <div className="flex-1 flex items-center justify-center p-12 lg:p-24 bg-white relative">
        <motion.div
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          className="w-full max-w-[440px] space-y-12"
        >
          <div className="flex flex-col items-start gap-4">
            <div className="p-3 rounded-2xl strawberry-gradient text-white">
              <Layers className="w-6 h-6" />
            </div>
            <div className="space-y-2">
              <h1 className="text-4xl font-black font-['Outfit'] text-slate-900 tracking-tight">SemanticChain</h1>
              <p className="text-slate-400 text-base font-medium">Entrez vos accès sécurisés pour continuer.</p>
            </div>
          </div>

          <form onSubmit={handleLogin} className="space-y-7">
            <div className="space-y-2">
              <label className="text-[11px] font-black text-slate-400 uppercase tracking-widest ml-1">Identifiant</label>
              <div className="relative group">
                <Mail className="w-5 h-5 absolute left-5 top-1/2 -translate-y-1/2 text-slate-300 group-focus-within:text-strawberry-500 transition-colors" />
                <input
                  type="email" value={email} onChange={(e) => setEmail(e.target.value)}
                  className="w-full bg-white border border-slate-100 rounded-2xl pl-14 pr-6 py-5 focus:outline-none focus:ring-1 focus:ring-strawberry-500/30 transition-all text-[15px] font-semibold text-slate-900 placeholder:text-slate-300 shadow-sm shadow-slate-100/50"
                  placeholder="nom@exemple.com" required
                />
              </div>
            </div>

            <div className="space-y-2">
              <div className="flex justify-between items-center px-1">
                <label className="text-[11px] font-black text-slate-400 uppercase tracking-widest">Mot de passe</label>
                <button type="button" className="text-[11px] font-black text-strawberry-500 hover:text-strawberry-600 uppercase tracking-widest">Oublié ?</button>
              </div>
              <div className="relative group">
                <Lock className="w-5 h-5 absolute left-5 top-1/2 -translate-y-1/2 text-slate-300 group-focus-within:text-strawberry-500 transition-colors" />
                <input
                  type="password" value={password} onChange={(e) => setPassword(e.target.value)}
                  className="w-full bg-white border border-slate-100 rounded-2xl pl-14 pr-16 py-5 focus:outline-none focus:ring-1 focus:ring-strawberry-500/30 transition-all text-[15px] font-semibold text-slate-900 placeholder:text-slate-300 shadow-sm shadow-slate-100/50"
                  placeholder="••••••••" required
                />
                <button type="button" className="absolute right-6 top-1/2 -translate-y-1/2 text-[10px] font-black text-slate-400 uppercase tracking-widest hover:text-slate-600 transition-colors">Afficher</button>
              </div>
            </div>

            <div className="flex items-center gap-3 px-2">
              <input type="checkbox" id="remember" className="w-4.5 h-4.5 rounded-lg border-slate-200 accent-strawberry-500 cursor-pointer" />
              <label htmlFor="remember" className="text-sm font-bold text-slate-400 cursor-pointer select-none">Rester connecté</label>
            </div>

            {error && (
              <motion.div
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                className="p-4 rounded-2xl bg-red-50 text-red-500 text-[13px] font-bold border border-red-100 flex items-center gap-3"
              >
                <AlertCircle className="w-5 h-5 flex-shrink-0" />
                {error}
              </motion.div>
            )}

            <div className="space-y-4 pt-4">
              <motion.button
                type="submit" disabled={loading}
                whileHover={{ scale: 1.01, translateY: -2 }}
                whileTap={{ scale: 0.98 }}
                className="w-full strawberry-gradient text-white font-bold py-5 rounded-2xl shadow-[0_20px_40px_-12px_rgba(255,51,102,0.3)] hover:shadow-[0_25px_50px_-12px_rgba(255,51,102,0.4)] transition-shadow flex items-center justify-center gap-3 text-base relative overflow-hidden group"
              >
                <div className="absolute inset-0 bg-white/20 translate-x-[-100%] group-hover:translate-x-[100%] transition-transform duration-700 ease-in-out skew-x-[-20deg]" />
                {loading ? <Loader2 className="w-6 h-6 animate-spin" /> : (
                  <span className="flex items-center gap-2 relative z-10">
                    Se connecter
                    <motion.div
                      animate={{ x: [0, 5, 0] }}
                      transition={{ duration: 1.5, repeat: Infinity, ease: "easeInOut" }}
                    >
                      <ChevronRight className="w-5 h-5" />
                    </motion.div>
                  </span>
                )}
              </motion.button>

              <div className="relative py-2 flex items-center justify-center">
                <div className="absolute inset-0 flex items-center"><div className="w-full border-t border-slate-100"></div></div>
                <span className="relative bg-white px-4 text-[10px] font-black text-slate-300 uppercase tracking-widest">ou continuer avec</span>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <button type="button" className="flex items-center justify-center gap-3 bg-white border border-slate-100 py-3.5 rounded-2xl hover:bg-slate-50 transition-all font-bold text-sm text-slate-600">
                  <Globe className="w-4 h-4 text-blue-500" /> Google
                </button>
                <button type="button" className="flex items-center justify-center gap-3 bg-white border border-slate-100 py-3.5 rounded-2xl hover:bg-slate-50 transition-all font-bold text-sm text-slate-600">
                  <ShieldCheck className="w-4 h-4 text-slate-900" /> Passkey
                </button>
              </div>
            </div>
          </form>

          <div className="text-center">
            <p className="text-sm font-bold text-slate-300">
              Pas encore de compte ? <button className="text-strawberry-500 hover:underline">Contactez l'administrateur</button>
            </p>
          </div>
        </motion.div>
      </div>
    </div>
  )
}

const SidebarAccordion = ({ icon: Icon, label, children, activePaths }) => {
  const location = useLocation()
  const [isOpen, setIsOpen] = useState(activePaths.includes(location.pathname))

  useEffect(() => {
    if (activePaths.includes(location.pathname)) setIsOpen(true)
  }, [location.pathname])

  return (
    <div className="space-y-1">
      <button
        onClick={() => setIsOpen(!isOpen)}
        className={`w-full flex items-center justify-between px-5 py-3.5 rounded-2xl transition-all duration-300 font-bold text-[13.5px] ${isOpen ? 'text-slate-900 bg-slate-50/50' : 'text-slate-400 hover:bg-slate-50/30'
          }`}
      >
        <div className="flex items-center gap-3 whitespace-nowrap">
          <Icon className="w-5 h-5" />
          <span>{label}</span>
        </div>
        <motion.div
          animate={{ rotate: isOpen ? 90 : 0 }}
          transition={{ duration: 0.2 }}
        >
          <ChevronRight className="w-4 h-4" />
        </motion.div>
      </button>

      <AnimatePresence>
        {isOpen && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            className="overflow-hidden pl-11 space-y-1"
          >
            {children}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}

const SidebarItem = ({ icon: Icon, label, to, isSub = false }) => {
  const location = useLocation()
  const active = location.pathname === to

  return (
    <Link
      to={to}
      className={`w-full flex items-center gap-3 px-5 py-3.5 rounded-2xl transition-all duration-300 font-bold text-[13.5px] group relative ${active
        ? 'text-strawberry-600 bg-strawberry-50/10'
        : 'text-slate-400 hover:text-slate-900 hover:bg-slate-50/30'
        }`}
    >
      {Icon && (
        <Icon className={`w-5 h-5 transition-all duration-300 ${active ? 'scale-110 text-strawberry-500' : 'group-hover:scale-110 group-hover:text-slate-600'
          }`} />
      )}

      <span className="relative z-10 transition-colors duration-300">{label}</span>
    </Link>
  )
}

const UserManagement = ({ roles }) => {
  const [users, setUsers] = useState([])
  const [isModalOpen, setIsModalOpen] = useState(false)
  const [editMode, setEditMode] = useState(false)
  const [currentUser, setCurrentUser] = useState({ email: '', full_name: '', password: '', role_ids: [] })
  const [formLoading, setFormLoading] = useState(false)

  const fetchUsers = async () => {
    try {
      const res = await axios.get(`${API_BASE_URL}/admin/users`)
      setUsers(res.data)
    } catch (err) { console.error(err) }
  }

  useEffect(() => { fetchUsers() }, [])

  const handleOpenCreate = () => {
    setEditMode(false)
    setCurrentUser({ email: '', full_name: '', password: '', role_ids: [] })
    setIsModalOpen(true)
  }

  const handleOpenEdit = (user) => {
    setEditMode(true)
    setCurrentUser({
      id: user.id,
      email: user.email,
      full_name: user.full_name,
      password: '',
      role_ids: user.roles.map(r => r.id)
    })
    setIsModalOpen(true)
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setFormLoading(true)
    try {
      if (editMode) {
        await axios.put(`${API_BASE_URL}/admin/users/${currentUser.id}`, currentUser)
      } else {
        await axios.post(`${API_BASE_URL}/admin/users`, currentUser)
      }
      setIsModalOpen(false)
      fetchUsers()
    } catch (err) {
      alert(err.response?.data?.detail || 'Une erreur est survenue')
    } finally { setFormLoading(false) }
  }

  const handleDelete = async (id) => {
    if (!confirm('Supprimer définitivement cet utilisateur ?')) return
    try {
      await axios.delete(`${API_BASE_URL}/admin/users/${id}`)
      fetchUsers()
    } catch (err) { alert('Erreur lors de la suppression') }
  }

  return (
    <div className="space-y-8">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold font-['Outfit'] text-slate-900 tracking-tight">Gestion des Utilisateurs</h2>
          <p className="text-slate-400 text-sm font-medium">Administration des comptes et accès système.</p>
        </div>
        <button
          onClick={handleOpenCreate}
          className="flex items-center gap-2 strawberry-gradient text-white px-6 py-3 rounded-2xl font-bold text-sm shadow-xl shadow-strawberry-50 hover:scale-105 transition-all"
        >
          <UserPlus className="w-5 h-5" />
          Nouveau Compte
        </button>
      </div>

      <div className="bg-white rounded-3xl overflow-hidden border border-slate-50 shadow-sm">
        <table className="w-full text-left text-sm">
          <thead className="bg-slate-50/30 text-slate-400 uppercase tracking-[0.15em] font-black text-[10px]">
            <tr>
              <th className="px-10 py-5">Collaborateur</th>
              <th className="px-10 py-5">Rôles Système</th>
              <th className="px-10 py-5">Statut</th>
              <th className="px-10 py-5 text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-50">
            {users.map((user) => (
              <tr key={user.id} className="hover:bg-slate-50/10 transition-colors group">
                <td className="px-10 py-5">
                  <div className="flex items-center gap-4">
                    <div className="w-11 h-11 rounded-2xl strawberry-gradient flex items-center justify-center text-white font-black text-base shadow-sm">
                      {user.full_name[0]}
                    </div>
                    <div>
                      <div className="font-bold text-slate-900 text-base">{user.full_name}</div>
                      <div className="text-slate-400 font-semibold text-xs">{user.email}</div>
                    </div>
                  </div>
                </td>
                <td className="px-10 py-5">
                  <div className="flex flex-wrap gap-2">
                    {user.roles.map(role => (
                      <span key={role.id} className="px-3 py-1 rounded-xl bg-blue-50/50 text-blue-600 text-[11px] font-bold border border-blue-100/30">
                        {role.name}
                      </span>
                    ))}
                  </div>
                </td>
                <td className="px-10 py-5">
                  <div className="flex items-center gap-2">
                    <div className={`w-2 h-2 rounded-full ${user.is_active ? 'bg-emerald-500' : 'bg-red-500'} animate-pulse`} />
                    <span className={`text-[11px] font-bold uppercase tracking-widest ${user.is_active ? 'text-emerald-600' : 'text-red-600'}`}>
                      {user.is_active ? 'Actif' : 'Suspendu'}
                    </span>
                  </div>
                </td>
                <td className="px-10 py-5 text-right">
                  <div className="flex items-center justify-end gap-2 opacity-0 group-hover:opacity-100 transition-opacity">
                    <button onClick={() => handleOpenEdit(user)} className="p-2.5 rounded-xl text-slate-400 hover:text-blue-500 hover:bg-blue-50 transition-all">
                      <Edit2 className="w-4.5 h-4.5" />
                    </button>
                    <button onClick={() => handleDelete(user.id)} className="p-2.5 rounded-xl text-slate-400 hover:text-red-500 hover:bg-red-50 transition-all">
                      <Trash2 className="w-4.5 h-4.5" />
                    </button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <AnimatePresence>
        {isModalOpen && (
          <FullScreenModal title={editMode ? "Paramétrage du Compte" : "Enrôlement Nouvel Utilisateur"} onClose={() => setIsModalOpen(false)}>
            <form onSubmit={handleSubmit} className="h-full flex flex-col gap-12">
              {/* Profile/Identity Header */}
              <div className="flex items-center gap-8">
                <div className="w-20 h-20 rounded-[32px] strawberry-gradient flex items-center justify-center text-white text-3xl font-black">
                  {currentUser.full_name ? currentUser.full_name[0] : <UserIcon className="w-10 h-10" />}
                </div>
                <div>
                  <h4 className="text-4xl font-black font-['Outfit'] text-slate-900 tracking-tight">
                    {editMode ? "Mise à jour du profil" : "Création d'identité"}
                  </h4>
                  <p className="text-slate-400 font-medium text-lg">Gérez les informations d'accès et les privilèges de votre collaborateur.</p>
                </div>
              </div>

              {/* Form Body */}
              <div className="grid grid-cols-1 lg:grid-cols-12 gap-16">
                {/* Left: Vital Info */}
                <div className="lg:col-span-5 space-y-10">
                  <div className="space-y-4">
                    <label className="text-[11px] font-black text-slate-400 uppercase tracking-[0.2em] ml-1">Identité Complète</label>
                    <input
                      type="text" required value={currentUser.full_name}
                      onChange={(e) => setCurrentUser({ ...currentUser, full_name: e.target.value })}
                      className="w-full bg-slate-50/30 border-2 border-slate-50 rounded-[24px] px-6 py-5 focus:border-strawberry-200 focus:bg-white outline-none transition-all text-lg font-bold text-slate-900"
                      placeholder="ex: Jean Dupont"
                    />
                  </div>

                  <div className="space-y-4">
                    <label className="text-[11px] font-black text-slate-400 uppercase tracking-[0.2em] ml-1">Adresse de Communication</label>
                    <input
                      type="email" required value={currentUser.email}
                      onChange={(e) => setCurrentUser({ ...currentUser, email: e.target.value })}
                      className="w-full bg-slate-50/30 border-2 border-slate-50 rounded-[24px] px-6 py-5 focus:border-strawberry-200 focus:bg-white outline-none transition-all text-lg font-bold text-slate-900"
                      placeholder="jean.dupont@semanticchain.com"
                    />
                  </div>

                  <div className="space-y-4">
                    <label className="text-[11px] font-black text-slate-400 uppercase tracking-[0.2em] ml-1">{editMode ? "Changement de Sécurité (Optionnel)" : "Clé d'Accès Initiale"}</label>
                    <input
                      type="password" required={!editMode} value={currentUser.password}
                      onChange={(e) => setCurrentUser({ ...currentUser, password: e.target.value })}
                      className="w-full bg-slate-50/30 border-2 border-slate-50 rounded-[24px] px-6 py-5 focus:border-strawberry-200 focus:bg-white outline-none transition-all text-lg font-bold text-slate-900"
                      placeholder="••••••••"
                    />
                  </div>
                </div>

                {/* Right: Role Assignment */}
                <div className="lg:col-span-7 space-y-8">
                  <div className="flex items-center justify-between px-2">
                    <label className="text-[11px] font-black text-slate-400 uppercase tracking-[0.2em]">Affectation du Rôle Métier</label>
                    <span className="text-[10px] font-black text-amber-600 bg-amber-50 px-3 py-1 rounded-full uppercase tracking-widest">Attribution unique</span>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4 max-h-[500px] overflow-y-auto pr-2 custom-scrollbar p-2">
                    {roles.map(role => (
                      <label key={role.id} className={`group cursor-pointer relative p-6 rounded-[32px] border-2 transition-all ${currentUser.role_ids?.[0] === role.id
                        ? 'border-strawberry-100 bg-white'
                        : 'border-slate-50 bg-slate-50/20 hover:border-slate-100'
                        }`}>
                        <div className="flex items-center gap-4">
                          <div className={`w-10 h-10 rounded-2xl flex items-center justify-center transition-all ${currentUser.role_ids?.[0] === role.id ? 'strawberry-gradient text-white scale-110' : 'bg-slate-100 text-slate-400'
                            }`}>
                            {React.createElement(getRoleIcon(role.name), { className: "w-5 h-5" })}
                          </div>
                          <div className="space-y-1">
                            <div className={`text-sm font-black tracking-tight ${currentUser.role_ids?.[0] === role.id ? 'text-slate-900' : 'text-slate-500'}`}>
                              {role.name}
                            </div>
                            <div className="text-[10px] text-slate-400 font-bold uppercase tracking-widest">
                              ID: {String(role.id).substring(0, 8)}
                            </div>
                          </div>
                        </div>
                        <input
                          type="checkbox" className="hidden"
                          checked={currentUser.role_ids?.[0] === role.id}
                          onChange={(e) => {
                            // Enforce single role: if checked, replace entire array with this role
                            if (e.target.checked) setCurrentUser({ ...currentUser, role_ids: [role.id] })
                            else setCurrentUser({ ...currentUser, role_ids: [] })
                          }}
                        />
                      </label>
                    ))}
                  </div>
                </div>
              </div>

              {/* Form Footer */}
              <div className="mt-auto pt-10 border-t border-slate-50 flex items-center justify-end gap-6">
                <button
                  type="button" onClick={() => setIsModalOpen(false)}
                  className="px-12 py-5 text-slate-400 font-black text-sm uppercase tracking-widest hover:text-slate-900 transition-all"
                >
                  Annuler l'opération
                </button>
                <button
                  type="submit" disabled={formLoading}
                  className="px-16 py-5 strawberry-gradient text-white rounded-[24px] font-black text-sm uppercase tracking-widest hover:brightness-110 active:scale-[0.98] transition-all flex items-center gap-4"
                >
                  {formLoading ? <Loader2 className="w-6 h-6 animate-spin" /> : editMode ? <CheckCircle2 className="w-6 h-6" /> : <UserPlus className="w-6 h-6" />}
                  {editMode ? "Valider le profil" : "Enrôler le collaborateur"}
                </button>
              </div>
            </form>
          </FullScreenModal>
        )}
      </AnimatePresence>
    </div>
  )
}

const RoleManagement = ({ onRolesUpdate, roles }) => {
  const [isModalOpen, setIsModalOpen] = useState(false)
  const [isDetailsOpen, setIsDetailsOpen] = useState(false)
  const [editMode, setEditMode] = useState(false)
  const [currentRole, setCurrentRole] = useState({ name: '', description: '', permission_ids: [] })
  const [allPermissions, setAllPermissions] = useState([])
  const [formLoading, setFormLoading] = useState(false)

  const fetchPermissions = async () => {
    try {
      const res = await axios.get(`${API_BASE_URL}/admin/permissions`)
      setAllPermissions(res.data)
    } catch (err) { console.error(err) }
  }

  useEffect(() => { fetchPermissions() }, [])

  const handleOpenCreate = () => {
    setEditMode(false)
    setCurrentRole({ name: '', description: '', permission_ids: [] })
    setIsModalOpen(true)
  }

  const handleOpenEdit = (role) => {
    setEditMode(true)
    setCurrentRole({
      ...role,
      permission_ids: role.permissions.map(p => p.id)
    })
    setIsModalOpen(true)
  }

  const handleOpenDetails = (role) => {
    setCurrentRole(role)
    setIsDetailsOpen(true)
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setFormLoading(true)
    try {
      const payload = {
        name: currentRole.name,
        description: currentRole.description,
        permission_ids: currentRole.permission_ids
      }
      if (editMode) {
        await axios.put(`${API_BASE_URL}/admin/roles/${currentRole.id}`, payload)
      } else {
        await axios.post(`${API_BASE_URL}/admin/roles`, payload)
      }
      setIsModalOpen(false)
      onRolesUpdate()
    } catch (err) { alert('Erreur lors de l\'enregistrement') }
    finally { setFormLoading(false) }
  }

  const handleDelete = async (id) => {
    if (!confirm('Supprimer ce rôle métier ?')) return
    try {
      await axios.delete(`${API_BASE_URL}/admin/roles/${id}`)
      onRolesUpdate()
    } catch (err) { alert('Erreur lors de la suppression') }
  }

  return (
    <div className="space-y-8">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold font-['Outfit'] text-slate-900 tracking-tight">Rôles & Permissions</h2>
          <p className="text-slate-400 text-sm font-medium">Définition des structures de privilèges.</p>
        </div>
        <button
          onClick={handleOpenCreate}
          className="flex items-center gap-2 strawberry-gradient text-white px-6 py-3 rounded-2xl font-bold text-sm shadow-xl shadow-strawberry-50 hover:scale-105 transition-all"
        >
          <Plus className="w-5 h-5" />
          Nouveau Rôle
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
        {roles.map((role) => {
          const Icon = getRoleIcon(role.name)
          const colorClass = getRoleColor(role.name)
          return (
            <div key={role.id} className="bg-white rounded-[40px] p-8 border border-slate-50 hover:border-strawberry-100 hover:shadow-xl hover:shadow-slate-100 transition-all group flex flex-col justify-between">
              <div>
                <div className="flex items-center justify-between mb-6">
                  <div className={`p-4 rounded-2xl transition-all duration-300 ${colorClass} group-hover:scale-110 shadow-sm`}>
                    <Icon className="w-6 h-6" />
                  </div>
                  <div className="flex items-center gap-2 opacity-0 group-hover:opacity-100 transition-opacity">
                    <button onClick={() => handleOpenEdit(role)} className="p-2.5 rounded-xl text-slate-300 hover:text-blue-500 hover:bg-blue-50 transition-all">
                      <Edit2 className="w-5 h-5" />
                    </button>
                    <button onClick={() => handleDelete(role.id)} className="p-2.5 rounded-xl text-slate-300 hover:text-red-500 hover:bg-red-50 transition-all">
                      <Trash2 className="w-5 h-5" />
                    </button>
                  </div>
                </div>
                <h3 className="font-bold text-lg text-slate-900 mb-3">{role.name}</h3>
                <p className="text-slate-400 text-[13px] font-medium leading-relaxed line-clamp-3">
                  {role.description}
                </p>
              </div>
              <div className="pt-6 mt-6 border-t border-slate-50 flex items-center justify-between">
                <span className="text-slate-300 font-bold text-[11px] uppercase tracking-[0.2em]">{role.permissions?.length || 0} Permissions</span>
                <button
                  onClick={() => handleOpenDetails(role)}
                  className="text-strawberry-600 font-black text-sm flex items-center gap-1.5 hover:gap-2.5 transition-all"
                >
                  Détails <ChevronRight className="w-4 h-4" />
                </button>
              </div>
            </div>
          )
        })}
      </div>

      <AnimatePresence>
        {isModalOpen && (
          <FullScreenModal title={editMode ? "Configuration du Rôle" : "Définition Nouveau Rôle"} onClose={() => setIsModalOpen(false)}>
            <form onSubmit={handleSubmit} className="h-full flex flex-col gap-12">
              {/* Form Header */}
              <div className="flex items-center gap-8">
                <div className="w-20 h-20 bg-blue-50/50 border border-blue-100 rounded-[32px] flex items-center justify-center text-blue-500">
                  <Fingerprint className="w-10 h-10" />
                </div>
                <div>
                  <h4 className="text-4xl font-black font-['Outfit'] text-slate-900 tracking-tight">
                    {editMode ? "Mise à jour des protocoles" : "Initialisation Identité"}
                  </h4>
                  <p className="text-slate-400 font-medium text-lg">Paramétrez les accès et les missions de l'acteur.</p>
                </div>
              </div>

              {/* Form Body */}
              <div className="grid grid-cols-1 lg:grid-cols-12 gap-16">
                {/* Left Side: General Info */}
                <div className="lg:col-span-5 space-y-10">
                  <div className="space-y-4">
                    <label className="text-[11px] font-black text-slate-400 uppercase tracking-[0.2em] ml-1">Intitulé Métier</label>
                    <input
                      type="text" required value={currentRole.name}
                      onChange={(e) => setCurrentRole({ ...currentRole, name: e.target.value })}
                      className="w-full bg-slate-50/30 border-2 border-slate-50 rounded-[24px] px-6 py-5 focus:border-strawberry-200 focus:bg-white outline-none transition-all text-lg font-bold text-slate-900 placeholder:text-slate-200"
                      placeholder="ex: Superviseur Logistique"
                    />
                  </div>

                  <div className="space-y-4">
                    <label className="text-[11px] font-black text-slate-400 uppercase tracking-[0.2em] ml-1">Définition des Responsabilités</label>
                    <textarea
                      required rows="6" value={currentRole.description}
                      onChange={(e) => setCurrentRole({ ...currentRole, description: e.target.value })}
                      className="w-full bg-slate-50/30 border-2 border-slate-50 rounded-[32px] px-6 py-6 focus:border-strawberry-200 focus:bg-white outline-none transition-all text-base font-medium text-slate-600 resize-none leading-relaxed"
                      placeholder="Décrivez les missions principales..."
                    />
                  </div>
                </div>

                {/* Right Side: Permissions Grid */}
                <div className="lg:col-span-7 space-y-8">
                  <div className="flex items-center justify-between px-2">
                    <label className="text-[11px] font-black text-slate-400 uppercase tracking-[0.2em]">Affectation des Privilèges</label>
                    <span className="text-[10px] font-black text-strawberry-500 bg-strawberry-50 px-3 py-1 rounded-full uppercase tracking-widest">
                      {currentRole.permission_ids.length} Sélectionnés
                    </span>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4 max-h-[500px] overflow-y-auto pr-2 custom-scrollbar p-2">
                    {allPermissions.map(perm => (
                      <label key={perm.id} className={`group cursor-pointer relative p-5 rounded-[28px] border-2 transition-all ${currentRole.permission_ids.includes(perm.id)
                        ? 'border-strawberry-100 bg-white'
                        : 'border-slate-50 bg-slate-50/20 hover:border-slate-100'
                        }`}>
                        <div className="flex items-start gap-4">
                          <div className={`w-6 h-6 rounded-lg flex items-center justify-center transition-colors ${currentRole.permission_ids.includes(perm.id) ? 'bg-strawberry-500 text-white' : 'bg-slate-100 text-transparent'
                            }`}>
                            <Check className="w-4 h-4" />
                          </div>
                          <div className="space-y-1">
                            <div className={`text-[13px] font-black tracking-tight ${currentRole.permission_ids.includes(perm.id) ? 'text-slate-900' : 'text-slate-500'}`}>
                              {perm.name}
                            </div>
                            <div className="text-[10px] text-slate-400 font-bold leading-tight line-clamp-2">
                              {perm.description}
                            </div>
                          </div>
                        </div>
                        <input
                          type="checkbox" className="hidden"
                          checked={currentRole.permission_ids.includes(perm.id)}
                          onChange={(e) => {
                            if (e.target.checked) setCurrentRole({ ...currentRole, permission_ids: [...currentRole.permission_ids, perm.id] })
                            else setCurrentRole({ ...currentRole, permission_ids: currentRole.permission_ids.filter(id => id !== perm.id) })
                          }}
                        />
                      </label>
                    ))}
                  </div>
                </div>
              </div>

              {/* Form Footer */}
              <div className="mt-auto pt-10 border-t border-slate-50 flex items-center justify-end gap-6">
                <button
                  type="button" onClick={() => setIsModalOpen(false)}
                  className="px-12 py-5 text-slate-400 font-black text-sm uppercase tracking-widest hover:text-slate-900 transition-all"
                >
                  Annuler
                </button>
                <button
                  type="submit" disabled={formLoading}
                  className="px-16 py-5 strawberry-gradient text-white rounded-[24px] font-black text-sm uppercase tracking-widest hover:brightness-110 active:scale-[0.98] transition-all flex items-center gap-4"
                >
                  {formLoading ? <Loader2 className="w-6 h-6 animate-spin" /> : <CheckCircle2 className="w-6 h-6" />}
                  {editMode ? "Confirmer les changements" : "Créer le rôle métier"}
                </button>
              </div>
            </form>
          </FullScreenModal>
        )}

        {isDetailsOpen && (
          <FullScreenModal title={`Dossier Professionnel : ${currentRole.name}`} onClose={() => setIsDetailsOpen(false)}>
            <div className="h-full flex flex-col lg:flex-row gap-20 relative">
              {/* Massive Watermark Initial */}
              <div className="absolute top-0 right-0 text-[300px] font-black text-slate-50/50 pointer-events-none select-none -mr-20 -mt-20">
                {currentRole.name[0]}
              </div>

              {/* Left Identity Panel (Fixed-like) */}
              <div className="w-full lg:w-[400px] space-y-12 relative z-10">
                <div className={`w-32 h-32 rounded-[48px] flex items-center justify-center border-8 border-slate-50 ${getRoleColor(currentRole.name)}`}>
                  <span className="text-5xl font-black font-['Outfit'] tracking-tighter">
                    {(() => {
                      let num = roles.findIndex(r => r.id === currentRole.id) + 1;
                      const roman = { M: 1000, CM: 900, D: 500, CD: 400, C: 100, XC: 90, L: 50, XL: 40, X: 10, IX: 9, V: 5, IV: 4, I: 1 };
                      let str = '';
                      for (let i in roman) {
                        while (num >= roman[i]) {
                          str += i;
                          num -= roman[i];
                        }
                      }
                      return str || 'I';
                    })()}
                  </span>
                </div>

                <div className="space-y-6">
                  <div className="space-y-2">
                    <div className="text-[11px] font-black text-strawberry-500 uppercase tracking-[0.3em]">Certification Métier</div>
                    <h4 className="text-6xl font-black font-['Outfit'] text-slate-900 leading-[0.9] tracking-tighter">
                      {currentRole.name.split(' ').map((word, i) => (
                        <span key={i} className="block">{word}</span>
                      ))}
                    </h4>
                  </div>

                  <div className="flex items-center gap-3">
                    <div className="px-4 py-2 rounded-xl bg-emerald-500 text-white text-[10px] font-black uppercase tracking-widest flex items-center gap-2">
                      <Check className="w-3.5 h-3.5" /> Statut Actif
                    </div>
                    <div className="px-4 py-2 rounded-xl bg-slate-900 text-white text-[10px] font-black uppercase tracking-widest">
                      v2.0
                    </div>
                  </div>
                </div>

                <div className="p-8 rounded-[40px] bg-slate-50/50 border border-slate-100 space-y-6 -ml-8">
                  <div className="text-[10px] font-bold text-slate-400 uppercase tracking-widest">Résumé de Mission</div>
                  <p className="text-slate-600 text-sm font-medium leading-relaxed italic">
                    "Garant de la conformité et de l'intégrité des flux de données pour le rôle {currentRole.name} au sein du réseau SemanticChain."
                  </p>
                </div>
              </div>

              {/* Right Content Area (Scrollable-like) */}
              <div className="flex-1 space-y-16 relative z-10">
                <div className="space-y-10">
                  <div className="flex items-center gap-6">
                    <div className="h-px flex-1 bg-slate-100" />
                    <span className="text-[11px] font-black text-slate-300 uppercase tracking-[0.4em]">Spécifications Techniques</span>
                    <div className="h-px flex-1 bg-slate-100" />
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-12">
                    <div className="space-y-6">
                      <h5 className="text-xl font-black font-['Outfit'] text-slate-900 flex items-center gap-3">
                        <Activity className="w-6 h-6 text-strawberry-500" /> Description du Poste
                      </h5>
                      <p className="text-slate-500 text-lg font-medium leading-relaxed">
                        {currentRole.description}
                      </p>
                    </div>

                    <div className="space-y-6">
                      <h5 className="text-xl font-black font-['Outfit'] text-slate-900 flex items-center gap-3">
                        <ShieldCheck className="w-6 h-6 text-blue-500" /> Droits d'Accès Système
                      </h5>
                      <div className="grid grid-cols-1 gap-4 max-h-[400px] overflow-y-auto pr-2 custom-scrollbar">
                        {currentRole.permissions?.map((p, i) => (
                          <div key={i} className="p-5 rounded-[32px] bg-white border border-slate-100 group hover:border-strawberry-100 transition-all">
                            <div className="flex items-center gap-3 mb-2">
                              <div className="w-2 h-2 rounded-full bg-strawberry-500" />
                              <span className="text-sm font-black text-slate-900 tracking-tight">{p.name}</span>
                            </div>
                            <p className="text-[11px] text-slate-400 font-medium leading-relaxed pl-5">
                              {p.description}
                            </p>
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>
                </div>

                {/* GS1 Compliance Section */}
                <div className="p-12 rounded-[56px] bg-slate-50/50 border border-slate-100 flex items-center justify-between gap-12">
                  <div className="space-y-4">
                    <h6 className="text-xl font-black font-['Outfit'] text-slate-900">Standard de Conformité GS1</h6>
                    <p className="text-slate-400 text-sm font-medium max-w-md">
                      Ce rôle est architecturé pour supporter les événements EPCIS et assurer une traçabilité granulaire conforme aux normes internationales.
                    </p>
                  </div>
                  <div className="w-32 h-32 rounded-full border-8 border-white bg-slate-100 flex items-center justify-center">
                    <QrCode className="w-12 h-12 text-slate-400" />
                  </div>
                </div>

                {/* Final Actions */}
                <div className="flex items-center justify-end gap-6 pt-10">
                  <button
                    onClick={() => setIsDetailsOpen(false)}
                    className="px-12 py-5 text-slate-400 font-black text-sm uppercase tracking-widest hover:text-slate-900 transition-all"
                  >
                    Retour
                  </button>
                  <button
                    onClick={() => { setIsDetailsOpen(false); handleOpenEdit(currentRole); }}
                    className="px-12 py-5 strawberry-gradient text-white rounded-2xl font-black text-sm uppercase tracking-widest hover:brightness-110 transition-all flex items-center gap-4"
                  >
                    Éditer les paramètres <ChevronRight className="w-6 h-6" />
                  </button>
                </div>
              </div>
            </div>
          </FullScreenModal>
        )}
      </AnimatePresence>
    </div>
  )
}

const Dashboard = ({ stats, user }) => (
  <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
    {[
      { label: 'Collaborateurs', value: stats.users, change: 'Total Actifs', icon: Users, color: 'text-blue-600', bg: 'bg-blue-50/40', border: 'border-blue-100/50' },
      { label: 'Rôles Définis', value: stats.roles, change: 'Configurés', icon: Shield, color: 'text-strawberry-600', bg: 'bg-strawberry-50/40', border: 'border-strawberry-100/50' },
      { label: 'Lots de Fraises', value: stats.lots, change: 'Module 2', icon: Database, color: 'text-emerald-600', bg: 'bg-emerald-50/40', border: 'border-emerald-100/50' }
    ].map((stat, i) => (
      <div key={i} className={`relative bg-white rounded-[32px] p-8 border ${stat.border} transition-all duration-300 group overflow-hidden`}>
        {/* Subtle Background Accent */}
        <div className={`absolute top-0 right-0 w-32 h-32 ${stat.bg} rounded-bl-[100px] -mr-10 -mt-10 transition-transform duration-500 group-hover:scale-110`} />

        <div className="relative z-10 space-y-8">
          <div className="flex items-center justify-between">
            <div className={`p-4 rounded-2xl ${stat.bg} ${stat.color}`}>
              <stat.icon className="w-7 h-7" />
            </div>
            <span className={`text-[10px] font-black uppercase tracking-[0.2em] px-3 py-1 rounded-full ${stat.bg} ${stat.color}`}>
              {stat.change}
            </span>
          </div>

          <div>
            <div className="text-5xl font-black font-['Outfit'] text-slate-900 tracking-tighter mb-1">
              {stat.value}
            </div>
            <div className="text-[11px] font-black text-slate-400 uppercase tracking-[0.2em]">
              {stat.label}
            </div>
          </div>
        </div>

        {/* Bottom Decorative Line */}
        <div className={`absolute bottom-0 left-8 right-8 h-1 rounded-t-full ${stat.bg} opacity-0 group-hover:opacity-100 transition-opacity duration-300`} />
      </div>
    ))}
  </div>
)

const Layout = ({ user, handleLogout, children }) => {
  const location = useLocation()
  const currentTab = location.pathname.substring(1) || 'dashboard'

  return (
    <div className="min-h-screen bg-white text-slate-900 flex font-['Inter']">
      <aside className="w-72 bg-white border-r border-slate-50 flex flex-col p-8 space-y-10 sticky top-0 h-screen z-20">
        <Link to="/dashboard" className="flex items-center gap-4 px-2">
          <div className="p-3 rounded-2xl strawberry-gradient text-white">
            <Layers className="w-6 h-6" />
          </div>
          <div className="font-black text-xl font-['Outfit'] tracking-tight">
            Semantic<span className="text-strawberry-500">Chain</span>
          </div>
        </Link>

        <nav className="flex-1 space-y-2">
          <div className="text-[10px] text-slate-300 font-bold uppercase tracking-[0.2em] px-5 mb-5">Principal</div>
          <SidebarItem icon={LayoutDashboard} label="Dashboard" to="/dashboard" />

          <SidebarAccordion
            icon={Users}
            label="Manager les utilisateurs"
            activePaths={['/users', '/roles']}
          >
            <SidebarItem icon={UserIcon} label="Utilisateurs" to="/users" isSub />
            <SidebarItem icon={Shield} label="Rôles & Accès" to="/roles" isSub />
          </SidebarAccordion>

          <SidebarAccordion
            icon={Activity}
            label="Traçabilité Live"
            activePaths={['/capture', '/history']}
          >
            <SidebarItem icon={Zap} label="Capture Récolte" to="/capture" isSub />
            <SidebarItem icon={Calendar} label="Historique Récoltes" to="/history" isSub />
            <SidebarItem icon={Database} label="Knowledge Graph" to="/graph" isSub />
            <SidebarItem icon={Link2} label="Registre Blockchain" to="/ledger" isSub />
            <SidebarItem icon={FileCode} label="SPARQL Explorer" to="/sparql" isSub />
            <SidebarItem icon={AlertTriangle} label="Anomalies" to="/anomalies" isSub />
          </SidebarAccordion>

          <SidebarItem icon={Settings} label="Ontologies" to="/standards" />
        </nav>

        <div className="pt-8 border-t border-slate-50">
          <button
            onClick={handleLogout}
            className="w-full flex items-center gap-4 px-5 py-4 rounded-2xl text-red-400 hover:bg-red-50/50 transition-all font-bold text-sm"
          >
            <LogOut className="w-5 h-5" />
            <span>Déconnexion</span>
          </button>
        </div>
      </aside>

      <main className="flex-1 p-12 max-w-7xl mx-auto overflow-y-auto">
        <header className="flex items-center justify-between mb-16">
          <div>
            <div className="flex items-center gap-2 text-[10px] font-bold text-slate-300 mb-2 uppercase tracking-widest">
              <span>Admin</span>
              <ChevronRight className="w-3 h-3" />
              <span className="text-strawberry-400 capitalize">{currentTab}</span>
            </div>
            <h1 className="text-3xl font-black font-['Outfit'] text-slate-900 tracking-tight">Bonjour, {user.full_name}</h1>
          </div>
          <div className="flex items-center gap-6">
            <div className="p-3.5 rounded-2xl bg-white border border-slate-50 hover:border-slate-100 transition-colors relative cursor-pointer shadow-sm">
              <Bell className="w-6 h-6 text-slate-300" />
              <div className="absolute top-3.5 right-3.5 w-2 h-2 bg-strawberry-500 rounded-full border-2 border-white" />
            </div>
            <div className="flex items-center gap-4 pl-6 border-l border-slate-50">
              <div className="text-right hidden sm:block">
                <div className="text-sm font-bold text-slate-900 leading-none">{user.full_name}</div>
                <div className="text-[10px] text-emerald-500 font-bold uppercase tracking-widest mt-1.5 flex items-center justify-end gap-1.5">
                  <div className="w-1.5 h-1.5 bg-emerald-500 rounded-full animate-pulse" />
                  Online
                </div>
              </div>
              <div className="w-12 h-12 rounded-2xl strawberry-gradient flex items-center justify-center font-black text-white text-lg">
                {user.full_name[0]}
              </div>
            </div>
          </div>
        </header>
        {children}
      </main>
    </div>
  )
}

const OntologyManagement = () => {
  const [classes, setClasses] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const fetchClasses = async () => {
      try {
        const res = await axios.get(`${API_BASE_URL}/trace/ontology/classes`)
        setClasses(res.data)
      } catch (err) { console.error(err) }
      finally { setLoading(false) }
    }
    fetchClasses()
  }, [])

  return (
    <div className="bg-white rounded-[40px] p-12 border border-slate-50 shadow-sm">
      <div className="flex items-center justify-between mb-12">
        <div className="flex items-center gap-4">
          <div className="p-4 rounded-2xl bg-strawberry-50/50 text-strawberry-500 shadow-sm">
            <Globe className="w-8 h-8" />
          </div>
          <div>
            <h2 className="text-2xl font-bold font-['Outfit'] text-slate-900 tracking-tight">Standards & Sémantique</h2>
            <p className="text-slate-400 text-sm font-medium">Concepts et ontologies du réseau SemanticChain.</p>
          </div>
        </div>
      </div>

      {loading ? (
        <div className="flex items-center justify-center py-20">
          <Loader2 className="w-10 h-10 animate-spin text-strawberry-500" />
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
          {Array.isArray(classes) && classes.map((cls, i) => (
            <motion.div
              key={i}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.1 }}
              className="p-8 rounded-[40px] bg-white border border-slate-100 space-y-6 hover:border-strawberry-100 transition-all group"
            >
              <div className="w-12 h-12 bg-slate-50 rounded-2xl flex items-center justify-center text-slate-400 group-hover:bg-strawberry-50 group-hover:text-strawberry-500 transition-colors">
                <Database className="w-6 h-6" />
              </div>
              <div>
                <h3 className="font-bold text-lg text-slate-900 mb-2">{cls.name}</h3>
                <p className="text-slate-400 text-sm font-medium leading-relaxed">
                  {cls.description}
                </p>
              </div>
              <div className="text-[10px] font-mono text-slate-300 break-all bg-slate-50/50 p-2 rounded-lg">
                {cls.id}
              </div>
            </motion.div>
          ))}
        </div>
      )}
    </div>
  )
}

const HarvestCapture = () => {
  const [formData, setFormData] = useState({
    batch_id: `LOT-${Math.floor(Math.random() * 10000)}`,
    farm_name: 'Coopérative fraise Larache',
    region: 'Larache',
    variety: 'Sabrina',
    brix: 9.0
  })
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [activeTab, setActiveTab] = useState('rdf')

  const handleImageChange = (e) => {
    const file = e.target.files[0]
    if (file) {
      const reader = new FileReader()
      reader.onloadend = () => {
        setFormData({ ...formData, image: reader.result })
      }
      reader.readAsDataURL(file)
    }
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    try {
      const res = await axios.post(`${API_BASE_URL}/trace/harvest`, formData)
      setResult(res.data)
      setActiveTab(res.data.ai_analysis ? 'ai' : 'vc')
    } catch (err) { alert('Erreur de capture') }
    finally { setLoading(false) }
  }

  return (
    <div className="space-y-12">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-3xl font-black font-['Outfit'] text-slate-900 tracking-tight">Capture de Récolte Sémantique</h2>
          <p className="text-slate-400 font-medium">Audit YOLOv8, validation SHACL, score de confiance, credential signé et ancrage.</p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-12">
        {/* Form Side */}
        <div className="bg-white rounded-[40px] p-10 border border-slate-50 shadow-sm space-y-8 h-fit">
          <form onSubmit={handleSubmit} className="space-y-6">
            <div className="grid grid-cols-2 gap-6">
              <div className="space-y-2">
                <label className="text-[11px] font-black text-slate-400 uppercase tracking-widest ml-2">ID du Lot</label>
                <input type="text" value={formData.batch_id} readOnly className="w-full bg-slate-50 border-2 border-slate-50 rounded-2xl px-6 py-4 font-bold text-slate-400 outline-none" />
              </div>
              <div className="space-y-2">
                <label className="text-[11px] font-black text-slate-400 uppercase tracking-widest ml-2">Qualité (Brix)</label>
                <input type="number" step="0.1" value={formData.brix || ""} onChange={e => {
                  const val = parseFloat(e.target.value);
                  setFormData({ ...formData, brix: isNaN(val) ? 0 : val });
                }} className="w-full bg-white border-2 border-slate-50 rounded-2xl px-6 py-4 font-bold text-slate-900 focus:border-strawberry-100 outline-none transition-all" />
              </div>
            </div>

            <div className="space-y-2">
              <label className="text-[11px] font-black text-slate-400 uppercase tracking-widest ml-2">Exploitation / Ferme</label>
              <input type="text" value={formData.farm_name} onChange={e => setFormData({ ...formData, farm_name: e.target.value })} className="w-full bg-white border-2 border-slate-50 rounded-2xl px-6 py-4 font-bold text-slate-900 focus:border-strawberry-100 outline-none transition-all" />
            </div>

            {/* Photo Upload Area */}
            <div className="space-y-2">
              <label className="text-[11px] font-black text-slate-400 uppercase tracking-widest ml-2">Audit Visuel (IA Validation)</label>
              <div className="relative group">
                <input type="file" accept="image/*" onChange={handleImageChange} className="absolute inset-0 w-full h-full opacity-0 cursor-pointer z-10" />
                <div className={`w-full aspect-video rounded-[32px] border-2 border-dashed flex flex-col items-center justify-center transition-all ${formData.image ? 'border-emerald-200 bg-emerald-50/30' : 'border-slate-100 bg-slate-50/50 group-hover:border-strawberry-100 group-hover:bg-strawberry-50/30'}`}>
                  {formData.image ? (
                    <img src={formData.image} className="w-full h-full object-cover rounded-[30px]" alt="Preview" />
                  ) : (
                    <>
                      <div className="w-12 h-12 rounded-2xl bg-white shadow-sm flex items-center justify-center text-slate-400 mb-4">
                        <Camera className="w-6 h-6" />
                      </div>
                      <span className="text-[10px] font-black text-slate-400 uppercase tracking-widest">Cliquez pour ajouter une photo</span>
                    </>
                  )}
                </div>
              </div>
            </div>

            <button type="submit" disabled={loading} className="w-full py-5 strawberry-gradient text-white rounded-2xl font-black text-sm uppercase tracking-widest hover:brightness-110 transition-all flex items-center justify-center gap-4 shadow-lg shadow-strawberry-200">
              {loading ? <Loader2 className="w-6 h-6 animate-spin" /> : <ShieldCheck className="w-6 h-6" />}
              Signer & Lancer l'Audit IA
            </button>
          </form>
        </div>

        {/* Result Side */}
        <div className="space-y-6">
          <div className="flex gap-2 p-1.5 bg-slate-100 rounded-2xl w-fit">
            {[['ai', 'Audit & Trust'], ['vc', 'Verifiable Credential'], ['rdf', 'RDF Graph']].map(([k, l]) => (
              <button key={k} onClick={() => setActiveTab(k)} className={`px-6 py-2.5 rounded-xl text-[10px] font-black uppercase tracking-widest transition-all ${activeTab === k ? 'bg-white text-slate-900 shadow-sm' : 'text-slate-400 hover:text-slate-600'}`}>{l}</button>
            ))}
          </div>

          <div className="bg-slate-900 rounded-[40px] p-10 text-white min-h-[550px] relative overflow-hidden group">
            <div className="absolute top-0 right-0 w-64 h-64 bg-strawberry-500/10 blur-[100px] -mr-32 -mt-32" />
            <div className="relative z-10 h-full flex flex-col">
              {result ? <CaptureResult result={result} tab={activeTab} batchId={formData.batch_id} /> : (
                <div className="flex-1 flex flex-col items-center justify-center text-slate-500 space-y-4">
                  <Database className="w-12 h-12 opacity-20" />
                  <p className="text-sm font-medium italic opacity-40">En attente de capture...</p>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

const TRUST_ROWS = [
  ['blockchain', 'Ledger anchoring', 'C_bc'],
  ['bridge', 'SHACL validation', 'C_br'],
  ['ai', 'AI quality', 'C_ai'],
  ['semantic', 'Coherence checks', 'C_sem'],
]
const VETO = { blockchain: 0.0, bridge: 0.4, ai: 0.3, semantic: 0.0 }

const verdictStyle = (trust) => {
  if (trust.override_applied) return ['Rejected (veto)', 'bg-red-500/10 text-red-400 border-red-500/30']
  if (trust.recommendation === 'TRUSTED') return ['Trusted', 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30']
  if (trust.recommendation === 'WARN') return ['Needs review', 'bg-amber-500/10 text-amber-400 border-amber-500/30']
  return ['Rejected', 'bg-red-500/10 text-red-400 border-red-500/30']
}

const shortRef = (r) => (r && r.ref ? `${r.ref.slice(0, 18)}...${r.ref.slice(-8)}` : 'not anchored')

const CaptureResult = ({ result, tab, batchId }) => {
  const ai = result.ai_analysis
  const trust = result.trust_metrics
  const vc = result.verifiable_credential
  const [verdict, verdictCls] = verdictStyle(trust)

  return (
    <div className="flex-1 flex flex-col">
      {tab === 'ai' && (
        <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="space-y-6 flex-1">
          <div className="flex items-center justify-between">
            <div className="text-[10px] font-black text-strawberry-400 uppercase tracking-[0.4em]">Semantic Bridge Report</div>
            <div className={`px-3 py-1 rounded-full text-[9px] font-black uppercase tracking-widest border ${verdictCls}`}>{verdict}</div>
          </div>

          <div className="grid grid-cols-3 gap-4">
            <div className="p-5 rounded-3xl bg-white/5 border border-white/10 text-center">
              <div className="text-[9px] font-black text-slate-500 uppercase tracking-widest mb-1">AI quality</div>
              <div className="text-3xl font-black text-white">{ai ? ai.quality_score : '-'}</div>
            </div>
            <div className="p-5 rounded-3xl bg-white/5 border border-white/10 text-center">
              <div className="text-[9px] font-black text-slate-500 uppercase tracking-widest mb-1">Detections</div>
              <div className="text-3xl font-black text-white">{ai ? ai.detections_count : '-'}</div>
            </div>
            <div className="p-5 rounded-3xl bg-white/5 border border-white/10 text-center">
              <div className="text-[9px] font-black text-slate-500 uppercase tracking-widest mb-1">Trust score</div>
              <div className="text-3xl font-black text-white">{trust.final_score.toFixed(2)}</div>
            </div>
          </div>

          {ai && ai.defects && ai.defects.length > 0 && (
            <div className="flex flex-wrap items-center gap-2">
              <BrainCircuit className="w-4 h-4 text-strawberry-400" />
              {ai.defects.slice(0, 4).map((d, i) => (
                <span key={i} className="px-3 py-1 rounded-lg bg-black/40 text-[10px] font-bold text-slate-300 border border-white/10">
                  {d.label.replace(/_/g, ' ')} ({d.confidence.toFixed(2)})
                </span>
              ))}
              <span className="text-[9px] text-slate-500 font-mono ml-1">{ai.model}</span>
            </div>
          )}

          <div className="p-6 rounded-3xl bg-white/5 border border-white/10 space-y-3">
            {TRUST_ROWS.map(([k, label, sym]) => {
              const v = trust.components[k]
              const vetoed = v !== undefined && v <= VETO[k]
              return (
                <div key={k} className="grid grid-cols-[150px_1fr_48px] items-center gap-4">
                  <div className="text-[11px] font-bold text-slate-300">{label} <span className="text-slate-500 font-mono text-[9px]">{sym}</span></div>
                  <div className="h-2 rounded-full bg-white/10 overflow-hidden">
                    <div className={`h-full rounded-full ${vetoed ? 'bg-red-500' : 'bg-emerald-500'}`} style={{ width: `${v === undefined ? 0 : Math.max(v * 100, 2)}%` }} />
                  </div>
                  <div className={`text-[11px] font-mono text-right ${vetoed ? 'text-red-400' : 'text-slate-300'}`}>{v === undefined ? 'n/a' : v.toFixed(2)}</div>
                </div>
              )
            })}
            {trust.override_applied && (
              <div className="flex items-center gap-2 pt-2 text-[10px] text-red-300">
                <AlertTriangle className="w-4 h-4" /> Veto: {trust.override_reasons.join('; ')}
              </div>
            )}
          </div>
        </motion.div>
      )}

      {tab === 'vc' && (
        <motion.div initial={{ opacity: 0, scale: 0.95 }} animate={{ opacity: 1, scale: 1 }} className="space-y-8 flex-1">
          <div className="flex items-center justify-between">
            <div className="text-[10px] font-black text-emerald-400 uppercase tracking-[0.4em]">W3C Verifiable Credential 2.0</div>
            <div className={`px-3 py-1 rounded-full text-[9px] font-black uppercase tracking-widest border ${result.verification.verified ? 'bg-emerald-500/10 text-emerald-500 border-emerald-500/20' : 'bg-red-500/10 text-red-400 border-red-500/30'}`}>
              {result.verification.verified ? 'Signature verified' : `Not verified: ${result.verification.reason}`}
            </div>
          </div>
          <div className="space-y-6 p-8 rounded-[32px] bg-white/5 border border-white/10">
            <div className="flex items-center gap-4">
              <div className="w-12 h-12 rounded-xl bg-emerald-500/20 text-emerald-500 flex items-center justify-center"><QrCode className="w-6 h-6" /></div>
              <div className="min-w-0">
                <div className="text-[10px] font-black text-slate-500 uppercase tracking-widest">Issuer (did:key)</div>
                <div className="text-xs font-mono text-emerald-400 break-all">{vc.issuer}</div>
              </div>
            </div>
            <div className="h-px bg-white/5" />
            <div className="grid grid-cols-3 gap-6">
              <div><div className="text-[10px] font-black text-slate-500 uppercase tracking-widest mb-1">Lot ID</div><div className="text-sm font-black text-white">{batchId}</div></div>
              <div><div className="text-[10px] font-black text-slate-500 uppercase tracking-widest mb-1">Trust score</div><div className="text-sm font-black text-white">{vc.credentialSubject.trustScore}</div></div>
              <div><div className="text-[10px] font-black text-slate-500 uppercase tracking-widest mb-1">Cryptosuite</div><div className="text-sm font-black text-white">{vc.proof.cryptosuite}</div></div>
            </div>
            <div className="pt-6 border-t border-white/5">
              <div className="text-[9px] font-black text-slate-500 uppercase tracking-widest mb-3 flex items-center gap-2"><Lock className="w-3 h-3" /> Data Integrity proof (Ed25519)</div>
              <div className="bg-black/40 p-4 rounded-xl font-mono text-[9px] text-slate-400 break-all leading-relaxed">{vc.proof.proofValue}</div>
            </div>
          </div>
        </motion.div>
      )}

      {tab === 'rdf' && (
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-6 flex-1">
          <div className="flex items-center justify-between">
            <div className="text-[10px] font-black text-strawberry-400 uppercase tracking-[0.4em]">EPCIS / PROV-O graph (Turtle)</div>
            <div className={`px-3 py-1 rounded-full text-[9px] font-black uppercase tracking-widest border ${result.shacl.conforms ? 'bg-emerald-500/10 text-emerald-500 border-emerald-500/20' : 'bg-red-500/10 text-red-400 border-red-500/30'}`}>
              {result.shacl.conforms ? 'SHACL conforms' : `${result.shacl.violations} SHACL violations`}
            </div>
          </div>
          <pre className="font-mono text-[10px] leading-relaxed text-slate-400 overflow-x-auto max-h-[380px]">{result.rdf_output}</pre>
        </motion.div>
      )}

      <div className="mt-auto pt-6 border-t border-white/5 grid grid-cols-2 gap-3">
        {[['Event anchor', result.event_anchor], ['Credential anchor', result.credential_anchor]].map(([l, r]) => (
          <div key={l} className="p-4 rounded-2xl bg-white/5 border border-white/10 flex items-center gap-3 min-w-0">
            <div className="w-9 h-9 shrink-0 rounded-xl bg-strawberry-500/20 text-strawberry-500 flex items-center justify-center"><Database className="w-4 h-4" /></div>
            <div className="min-w-0">
              <div className="text-[9px] font-black text-slate-500 uppercase tracking-widest">{l}{r && r.block !== undefined ? ` (block ${r.block})` : ''}</div>
              <div className="text-[10px] font-mono text-strawberry-400 truncate">{shortRef(r)}</div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

const HarvestHistory = () => {
  const [history, setHistory] = useState([])
  const [loading, setLoading] = useState(true)
  const [searchTerm, setSearchTerm] = useState('')
  const [selectedHarvest, setSelectedHarvest] = useState(null)
  const [isZoomed, setIsZoomed] = useState(false)

  const handleDownloadPDF = () => {
    window.print()
  }

  useEffect(() => {
    const fetchHistory = async () => {
      try {
        const res = await axios.get(`${API_BASE_URL}/trace/history`)
        setHistory(res.data)
      } catch (err) { console.error(err) }
      finally { setLoading(false) }
    }
    fetchHistory()
  }, [])

  const filteredHistory = history.filter(h =>
    h.batch_id.toLowerCase().includes(searchTerm.toLowerCase()) ||
    h.farm.toLowerCase().includes(searchTerm.toLowerCase())
  )

  return (
    <div className="space-y-12">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-6">
        <div>
          <h2 className="text-3xl font-black font-['Outfit'] text-slate-900 tracking-tight">Historique de Traçabilité</h2>
          <p className="text-slate-400 font-medium">Archives sémantiques des récoltes auditées par IA.</p>
        </div>

        <div className="relative w-full md:w-80">
          <Search className="w-5 h-5 absolute left-5 top-1/2 -translate-y-1/2 text-slate-300" />
          <input
            type="text" placeholder="Rechercher un lot..."
            value={searchTerm} onChange={e => setSearchTerm(e.target.value)}
            className="w-full bg-white border border-slate-100 rounded-2xl pl-14 pr-6 py-4 text-sm font-bold text-slate-900 outline-none focus:border-strawberry-100 shadow-sm transition-all"
          />
        </div>
      </div>

      {loading ? (
        <div className="flex items-center justify-center py-20">
          <Loader2 className="w-10 h-10 animate-spin text-strawberry-500" />
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-6">
          {filteredHistory.map((item, i) => (
            <motion.div
              key={i}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.05 }}
              className="bg-white rounded-[32px] p-8 border border-slate-50 shadow-sm hover:shadow-xl hover:shadow-slate-100/50 transition-all group flex flex-col md:flex-row items-center justify-between gap-8"
            >
              <div className="flex items-center gap-6">
                <div className={`w-16 h-16 rounded-[24px] flex items-center justify-center shadow-sm transition-transform group-hover:scale-110 ${item.quality_score >= 90 ? 'bg-emerald-50 text-emerald-500' : 'bg-amber-50 text-amber-500'}`}>
                  <Calendar className="w-8 h-8" />
                </div>
                <div className="space-y-1">
                  <div className="flex items-center gap-3">
                    <span className="text-xl font-black text-slate-900 tracking-tight">{item.batch_id}</span>
                    <span className={`px-3 py-1 rounded-full text-[9px] font-black uppercase tracking-widest border ${item.quality_score >= 90 ? 'bg-emerald-500/10 text-emerald-500 border-emerald-500/20' : 'bg-amber-500/10 text-amber-500 border-amber-500/20'}`}>
                      Quality {item.quality_score}%
                    </span>
                  </div>
                  <div className="text-sm font-bold text-slate-400 flex items-center gap-2">
                    <Factory className="w-4 h-4" /> {item.farm}
                    <span className="mx-2 opacity-20">|</span>
                    <span className="text-[11px] font-mono opacity-60">{new Date(item.date).toLocaleDateString()}</span>
                  </div>
                </div>
              </div>

              <div className="flex flex-col items-end gap-3 text-right">
                <div className="text-[10px] font-black text-slate-300 uppercase tracking-widest">IA Summary</div>
                <div className="text-sm font-medium text-slate-500 max-w-md italic">
                  "{item.ai_summary}"
                </div>
                {item.image && (
                  <div className="flex items-center gap-2 px-3 py-1 rounded-full bg-strawberry-50 text-strawberry-500 text-[10px] font-black uppercase tracking-widest">
                    <Camera className="w-3 h-3" /> Audit Photo Attached
                  </div>
                )}
              </div>

              <button
                onClick={() => setSelectedHarvest(item)}
                className="px-6 py-4 rounded-2xl bg-slate-50 text-slate-400 font-black text-[10px] uppercase tracking-widest hover:bg-strawberry-50 hover:text-strawberry-500 transition-all flex items-center gap-2"
              >
                Détails Certificat <ChevronRight className="w-4 h-4" />
              </button>
            </motion.div>
          ))}
        </div>
      )}

      <AnimatePresence>
        {selectedHarvest && (
          <FullScreenModal
            title={`Digital Audit Passport : ${selectedHarvest.batch_id}`}
            onClose={() => setSelectedHarvest(null)}
          >
            <div className="max-w-4xl mx-auto space-y-12">
              {/* Header Info */}
              <div className="flex items-center justify-between no-print">
                <div className="flex items-center gap-6">
                  <div className="w-20 h-20 rounded-[32px] strawberry-gradient flex items-center justify-center text-white">
                    <QrCode className="w-10 h-10" />
                  </div>
                  <div>
                    <h4 className="text-4xl font-black font-['Outfit'] text-slate-900 tracking-tight">{selectedHarvest.batch_id}</h4>
                    <p className="text-slate-400 font-medium">Récolte certifiée le {new Date(selectedHarvest.date).toLocaleDateString()} à {new Date(selectedHarvest.date).toLocaleTimeString()}</p>
                  </div>
                </div>
                <div className="flex items-center gap-4">
                  <button
                    onClick={handleDownloadPDF}
                    className="px-6 py-3 rounded-2xl bg-white border border-slate-100 text-slate-900 font-black text-[11px] uppercase tracking-widest hover:bg-slate-50 transition-all flex items-center gap-3 shadow-sm"
                  >
                    <Download className="w-4 h-4" /> Télécharger PDF
                  </button>
                  <div className="px-6 py-3 rounded-2xl bg-emerald-50 text-emerald-600 border border-emerald-100 font-black text-xs uppercase tracking-widest flex items-center gap-3">
                    <ShieldCheck className="w-5 h-5" /> Signature Valide
                  </div>
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
                <div className="p-8 rounded-[40px] bg-slate-50 border border-slate-100 text-center flex flex-col justify-center items-center min-h-[160px] space-y-3">
                  <div className="text-[10px] font-black text-slate-400 uppercase tracking-widest">Score Qualité IA</div>
                  <div className={`text-5xl font-black leading-none ${selectedHarvest.quality_score >= 90 ? 'text-emerald-500' : 'text-amber-500'}`}>{selectedHarvest.quality_score}%</div>
                </div>
                <div className="p-8 rounded-[40px] bg-slate-50 border border-slate-100 text-center flex flex-col justify-center items-center min-h-[160px] space-y-3">
                  <div className="text-[10px] font-black text-slate-400 uppercase tracking-widest">Origine</div>
                  <div className="text-xl font-black text-slate-900 leading-tight">
                    {selectedHarvest.farm.replace(/_/g, ' ')}
                  </div>
                </div>
                <div className="p-8 rounded-[40px] bg-slate-50 border border-slate-100 text-center flex flex-col justify-center items-center min-h-[160px] space-y-3">
                  <div className="text-[10px] font-black text-slate-400 uppercase tracking-widest">Standard</div>
                  <div className="text-xl font-black text-slate-900 leading-tight">GS1 Digital Link</div>
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-12">
                {/* Visual Evidence Section */}
                <div className="space-y-6">
                  <div className="text-[10px] font-black text-slate-400 uppercase tracking-widest flex items-center gap-2">
                    <Camera className="w-4 h-4" /> Preuve Visuelle (Audit IA)
                  </div>
                  <div className="aspect-video rounded-[32px] overflow-hidden border-4 border-white shadow-xl relative group cursor-zoom-in">
                    {selectedHarvest.image ? (
                      <>
                        <img
                          src={selectedHarvest.image}
                          onClick={() => setIsZoomed(true)}
                          className="w-full h-full object-cover transition-transform duration-500 group-hover:scale-110"
                          alt="Audit"
                        />
                        <div className="absolute top-4 right-4 p-3 rounded-2xl bg-black/50 text-white backdrop-blur-md opacity-0 group-hover:opacity-100 transition-opacity">
                          <Maximize2 className="w-5 h-5" />
                        </div>
                      </>
                    ) : (
                      <div className="w-full h-full bg-slate-100 flex items-center justify-center text-slate-300 italic text-sm">
                        Aucune image archivée
                      </div>
                    )}
                    <div className="absolute inset-0 bg-strawberry-500/10 mix-blend-multiply opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none" />
                  </div>
                </div>

                {/* AI Summary Section */}
                <div className="bg-slate-900 rounded-[32px] p-8 text-white relative overflow-hidden flex flex-col justify-between">
                  <div className="absolute top-0 right-0 w-32 h-32 bg-strawberry-500/10 blur-[60px] -mr-16 -mt-16" />
                  <div className="space-y-6 relative z-10">
                    <div className="flex items-center gap-3 text-strawberry-400">
                      <BrainCircuit className="w-6 h-6" />
                      <h5 className="text-sm font-black uppercase tracking-widest">Rapport IA</h5>
                    </div>
                    <p className="text-base font-medium leading-relaxed text-slate-300 italic">
                      "{selectedHarvest.ai_summary}"
                    </p>
                  </div>
                  <div className="pt-6 mt-6 border-t border-white/10 flex items-center gap-4 relative z-10">
                    <div className="w-10 h-10 rounded-lg bg-white/5 flex items-center justify-center">
                      <Database className="w-5 h-5 text-slate-500" />
                    </div>
                    <div>
                      <div className="text-[8px] font-black text-slate-500 uppercase tracking-widest">Knowledge ID</div>
                      <div className="text-[10px] font-mono text-strawberry-200">{selectedHarvest.id}</div>
                    </div>
                  </div>
                </div>
              </div>

              <div className="flex justify-center no-print">
                <button
                  onClick={() => setSelectedHarvest(null)}
                  className="px-12 py-5 bg-slate-900 text-white rounded-2xl font-black text-sm uppercase tracking-widest hover:scale-105 transition-all"
                >
                  Fermer le Certificat
                </button>
              </div>
            </div>
          </FullScreenModal>
        )}

        {isZoomed && selectedHarvest?.image && (
          <motion.div
            initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
            onClick={() => setIsZoomed(false)}
            className="fixed inset-0 z-[200] bg-slate-900/95 flex items-center justify-center p-12 cursor-zoom-out"
          >
            <motion.img
              initial={{ scale: 0.9, y: 20 }} animate={{ scale: 1, y: 0 }}
              src={selectedHarvest.image}
              className="max-w-full max-h-full rounded-[40px] shadow-2xl border-4 border-white/10"
            />
            <button className="absolute top-10 right-10 p-4 rounded-2xl bg-white/10 text-white hover:bg-white/20 transition-all">
              <X className="w-8 h-8" />
            </button>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}

const BlockchainLedger = () => {
  const [blocks, setBlocks] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const fetchBlocks = async () => {
      try {
        const res = await axios.get(`${API_BASE_URL}/trace/blockchain`)
        setBlocks(res.data)
      } catch (err) { console.error(err) }
      finally { setLoading(false) }
    }
    fetchBlocks()
  }, [])

  return (
    <div className="space-y-12">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-3xl font-black font-['Outfit'] text-slate-900 tracking-tight">Registre Blockchain</h2>
          <p className="text-slate-400 font-medium">Historique immuable des événements de traçabilité ancrés.</p>
        </div>
        <div className="px-6 py-3 rounded-2xl bg-emerald-50 text-emerald-600 border border-emerald-100 text-xs font-black uppercase tracking-widest flex items-center gap-3 shadow-sm">
          <div className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
          Consensus Active
        </div>
      </div>

      <div className="relative space-y-12">
        {/* Vertical Line */}
        <div className="absolute left-10 top-0 bottom-0 w-1 bg-slate-100 rounded-full" />

        {blocks.map((block, i) => (
          <motion.div
            key={i}
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: i * 0.1 }}
            className="relative pl-24"
          >
            {/* Dot */}
            <div className={`absolute left-[34px] top-1/2 -translate-y-1/2 w-4 h-4 rounded-full border-4 border-white shadow-sm z-10 ${block.index === 0 ? 'bg-slate-400' : 'bg-strawberry-500'}`} />

            <div className="bg-white rounded-[40px] p-10 border border-slate-50 shadow-sm hover:shadow-md transition-all group">
              <div className="flex flex-col md:flex-row md:items-center justify-between gap-8">
                <div className="space-y-4 flex-1">
                  <div className="flex items-center gap-4">
                    <span className="px-3 py-1 rounded-lg bg-slate-900 text-white text-[10px] font-black uppercase tracking-widest">Block #{block.index}</span>
                    <span className="text-[11px] font-bold text-slate-400 uppercase tracking-widest">Verified by SHA-256</span>
                  </div>
                  <h3 className="font-black text-xl text-slate-900 tracking-tight">
                    {typeof block.data === 'string' ? block.data : block.data.event}
                  </h3>
                  <div className="space-y-2">
                    <div className="text-[9px] font-black text-slate-400 uppercase tracking-widest">Transaction Hash</div>
                    <div className="text-[11px] font-mono text-strawberry-500 break-all bg-strawberry-50/50 p-4 rounded-2xl border border-strawberry-100">
                      {block.hash}
                    </div>
                  </div>
                </div>

                <div className="text-right shrink-0">
                  <div className="text-[10px] font-black text-slate-400 uppercase tracking-widest mb-2">Timestamp</div>
                  <div className="text-sm font-bold text-slate-600 bg-slate-50 px-4 py-2 rounded-xl">
                    {new Date(block.timestamp).toLocaleString()}
                  </div>
                </div>
              </div>

              {block.index > 0 && (
                <div className="mt-8 pt-8 border-t border-slate-50 flex items-center gap-4 text-xs font-medium text-slate-400">
                  <Link2 className="w-5 h-5 text-slate-300" />
                  <span>Previous Hash: <span className="font-mono text-[10px] opacity-60 ml-2">{block.previous_hash}</span></span>
                </div>
              )}
            </div>
          </motion.div>
        ))}
      </div>
    </div>
  )
}

const GraphExplorer = () => {
  const [graphData, setGraphData] = useState({ nodes: [], links: [] })
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const fetchGraph = async () => {
      try {
        const res = await axios.get(`${API_BASE_URL}/trace/graph`)
        setGraphData(res.data)
      } catch (err) { console.error(err) }
      finally { setLoading(false) }
    }
    fetchGraph()
  }, [])

  return (
    <div className="space-y-8 h-full flex flex-col">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-3xl font-black font-['Outfit'] text-slate-900 tracking-tight">Explorateur de Graphe</h2>
          <p className="text-slate-400 font-medium">Visualisation en temps réel du Knowledge Graph de traçabilité.</p>
        </div>
        <button
          onClick={() => window.location.reload()}
          className="p-4 rounded-2xl bg-white border border-slate-100 text-slate-400 hover:text-strawberry-500 transition-all shadow-sm"
        >
          <Sparkles className="w-6 h-6" />
        </button>
      </div>

      <div className="flex-1 bg-white rounded-[40px] border border-slate-100 shadow-xl overflow-hidden relative min-h-[600px]">
        {loading ? (
          <div className="absolute inset-0 flex items-center justify-center bg-white/80 z-10">
            <Loader2 className="w-10 h-10 animate-spin text-strawberry-500" />
          </div>
        ) : graphData.nodes.length === 0 ? (
          <div className="absolute inset-0 flex flex-col items-center justify-center text-slate-300 space-y-4">
            <Activity className="w-16 h-16 opacity-20" />
            <p className="font-bold italic">Aucune donnée sémantique à visualiser. Capturez un événement !</p>
          </div>
        ) : (
          <ForceGraph2D
            graphData={graphData}
            nodeLabel="label"
            nodeAutoColorBy="label"
            linkDirectionalArrowLength={6}
            linkDirectionalArrowRelPos={1}
            linkCurvature={0.2}
            linkLabel="label"
            nodeCanvasObject={(node, ctx, globalScale) => {
              const label = node.label;
              const fontSize = 12 / globalScale;
              ctx.font = `${fontSize}px Outfit`;
              const textWidth = ctx.measureText(label).width;
              const bckgDimensions = [textWidth, fontSize].map(n => n + fontSize * 0.5); // some padding

              ctx.fillStyle = 'rgba(255, 255, 255, 0.9)';
              ctx.beginPath();
              ctx.roundRect(node.x - bckgDimensions[0] / 2, node.y - bckgDimensions[1] / 2, bckgDimensions[0], bckgDimensions[1], 5);
              ctx.fill();

              ctx.textAlign = 'center';
              ctx.textBaseline = 'middle';
              ctx.fillStyle = '#1e293b'; // slate-800
              ctx.fillText(label, node.x, node.y);

              node.__bckgDimensions = bckgDimensions; // to reuse in nodePointerAreaPaint
            }}
          />
        )}
      </div>
    </div>
  )
}

function App() {
  const [user, setUser] = useState(null)
  const [checkingAuth, setCheckingAuth] = useState(true)
  const [roles, setRoles] = useState([])
  const [stats, setStats] = useState({ users: 0, roles: 0, lots: 0, compliance: '98%' })

  const fetchRoles = async () => {
    try {
      const res = await axios.get(`${API_BASE_URL}/admin/roles`)
      setRoles(res.data)
    } catch (err) { console.error(err) }
  }

  const fetchStats = async () => {
    try {
      const res = await axios.get(`${API_BASE_URL}/admin/stats`)
      setStats(res.data)
    } catch (err) { console.error(err) }
  }

  useEffect(() => {
    const checkAuth = async () => {
      try {
        const res = await axios.get(`${API_BASE_URL}/auth/me`)
        setUser(res.data)
        fetchRoles()
        fetchStats()
      } catch (err) { setUser(null) }
      finally { setCheckingAuth(false) }
    }
    checkAuth()
  }, [])

  const handleLogout = async () => {
    try {
      await axios.post(`${API_BASE_URL}/auth/logout`)
      setUser(null)
    } catch (err) { console.error(err) }
  }

  if (checkingAuth) {
    return (
      <div className="min-h-screen bg-white flex items-center justify-center">
        <div className="w-12 h-12 border-2 border-slate-100 border-t-strawberry-500 rounded-full animate-spin" />
      </div>
    )
  }

  return (
    <Router>
      <Routes>
        <Route path="/login" element={user ? <Navigate to="/dashboard" /> : <LoginPage onLoginSuccess={setUser} />} />
        <Route path="/verify/:batchId" element={<ConsumerView />} />
        <Route path="/" element={<Navigate to={user ? "/dashboard" : "/login"} />} />

        {/* Protected Routes */}
        <Route path="/dashboard" element={user ? <Layout user={user} handleLogout={handleLogout}><Dashboard stats={stats} user={user} /></Layout> : <Navigate to="/login" />} />
        <Route path="/users" element={user ? <Layout user={user} handleLogout={handleLogout}><UserManagement roles={roles} /></Layout> : <Navigate to="/login" />} />
        <Route path="/roles" element={user ? <Layout user={user} handleLogout={handleLogout}><RoleManagement roles={roles} onRolesUpdate={fetchRoles} /></Layout> : <Navigate to="/login" />} />
        <Route path="/standards" element={user ? <Layout user={user} handleLogout={handleLogout}><OntologyManagement /></Layout> : <Navigate to="/login" />} />
        <Route path="/capture" element={user ? <Layout user={user} handleLogout={handleLogout}><HarvestCapture /></Layout> : <Navigate to="/login" />} />
        <Route path="/history" element={user ? <Layout user={user} handleLogout={handleLogout}><HarvestHistory /></Layout> : <Navigate to="/login" />} />
        <Route path="/graph" element={user ? <Layout user={user} handleLogout={handleLogout}><KnowledgeGraphView /></Layout> : <Navigate to="/login" />} />
        <Route path="/ledger" element={user ? <Layout user={user} handleLogout={handleLogout}><BlockchainLedger /></Layout> : <Navigate to="/login" />} />
        <Route path="/sparql" element={user ? <Layout user={user} handleLogout={handleLogout}><SparqlExplorer /></Layout> : <Navigate to="/login" />} />
        <Route path="/anomalies" element={user ? <Layout user={user} handleLogout={handleLogout}><AnomalyDashboard /></Layout> : <Navigate to="/login" />} />

      </Routes>
    </Router>
  )
}

export default App
