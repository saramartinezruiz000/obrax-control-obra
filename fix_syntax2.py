import re

with open('src/app/page.tsx', 'r', encoding='utf-8') as f:
    content = f.read()

# We need to replace the bad block with the correct block
bad_block = """            {currentUser.role !== 'SUPERADMIN' && (
              <>
                <button 
                  onClick={() => setMainView("Inventario")}
                  className={`flex-none px-4 py-2 text-sm font-medium rounded-md transition-colors flex items-center justify-center ${mainView === "Inventario" ? 'bg-slate-700 text-white shadow' : 'text-slate-400 hover:text-slate-200'}`}
                >
                  <ListTodo size={16} className="mr-2" />
                  Operación
                </button>
                <button 
                  onClick={() => setMainView("Rendimientos")}
                  className={`flex-none px-4 py-2 text-sm font-medium rounded-md transition-colors flex items-center justify-center ${mainView === "Rendimientos" ? 'bg-slate-700 text-white shadow' : 'text-slate-400 hover:text-slate-200'}`}
                >
                  <BarChart3 size={16} className="mr-2" />
                  Rendimientos
                </button>
              </>
            )}
            
            {currentUser.role === 'SUPERADMIN' && (
              <button 
                onClick={() => setMainView("SuperAdmin")}
                className={`flex-none px-4 py-2 text-sm font-medium rounded-md transition-colors flex items-center justify-center ${mainView === "SuperAdmin" ? 'bg-indigo-600 text-white shadow' : 'text-slate-400 hover:text-slate-200'}`}
              >
                <Settings size={16} className="mr-2" />
                Panel SaaS
              </button>
            )}

            {currentUser.role === "ADMIN" && (
              <button 
                onClick={() => setMainView("Config")}
                className={`flex-none px-4 py-2 text-sm font-medium rounded-md transition-colors flex items-center justify-center ${mainView === "Config" ? 'bg-industrial-blue text-white shadow' : 'text-slate-400 hover:text-slate-200'}`}
              >
                <Settings size={16} className="mr-2" />
                Admin
              </button>
            )}
          </div>
          
          <div className="hidden md:flex items-center space-x-4">
            {offlineQueue.length > 0 && (
              <div className="flex items-center space-x-2 bg-slate-700 px-3 py-1 rounded-full border border-safety-orange/50">
                <span className="relative flex h-3 w-3">
                  <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-safety-orange opacity-75"></span>
                  <span className="relative inline-flex rounded-full h-3 w-3 bg-safety-orange"></span>
                </span>
                <span className="text-xs text-safety-orange font-medium">
                  {offlineQueue.length} Pendientes
                </span>
              </div>
            )}
            
            <div className={`flex items-center space-x-1 px-3 py-1 rounded-full text-xs font-semibold ${isOnline ? 'bg-green-900/50 text-green-400' : 'bg-red-900/50 text-red-400'}`}>
              {isOnline ? <Wifi size={14} /> : <WifiOff size={14} />}
            </div>
            
            {/* User Dropdown / Logout */}
            <div className="flex items-center pl-4 border-l border-slate-700">
              <div className="text-right mr-3 hidden lg:block">
                <p className="text-sm font-bold text-white">{currentUser.nombre}</p>
                <p className="text-xs text-slate-400">{currentUser.role}</p>
              </div>
              <button onClick={handleLogout} className="p-2 bg-slate-900 hover:bg-slate-700 text-slate-300 rounded-lg transition-colors border border-slate-700" title="Cerrar Sesión">
                <LogOut size={18} />
              </button>
            </div>
          </div>
        </div>
      </nav>"""

good_block = """            <button 
              type="submit"
              className="w-full py-3 bg-industrial-blue hover:bg-blue-700 rounded-lg font-bold text-white transition-colors flex justify-center items-center"
            >
              Iniciar Sesión
            </button>
          </form>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-900 font-sans text-slate-200">
      <nav className="bg-slate-800 border-b border-slate-700 sticky top-0 z-50 shadow-md">
        <div className="max-w-7xl mx-auto px-4 h-16 flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <div className="bg-industrial-blue p-2 rounded-lg">
              <HardHat className="text-white" size={20} />
            </div>
            <span className="font-bold text-lg text-white tracking-tight">ConTech ERP</span>
          </div>
          
          <div className="flex flex-1 justify-center space-x-1 md:space-x-2 px-4 overflow-x-auto">
            {currentUser.role !== 'SUPERADMIN' && (
              <>
                <button 
                  onClick={() => setMainView("Inventario")}
                  className={`flex-none px-4 py-2 text-sm font-medium rounded-md transition-colors flex items-center justify-center ${mainView === "Inventario" ? 'bg-slate-700 text-white shadow' : 'text-slate-400 hover:text-slate-200'}`}
                >
                  <ListTodo size={16} className="mr-2" />
                  Operación
                </button>
                <button 
                  onClick={() => setMainView("Rendimientos")}
                  className={`flex-none px-4 py-2 text-sm font-medium rounded-md transition-colors flex items-center justify-center ${mainView === "Rendimientos" ? 'bg-slate-700 text-white shadow' : 'text-slate-400 hover:text-slate-200'}`}
                >
                  <BarChart3 size={16} className="mr-2" />
                  Rendimientos
                </button>
              </>
            )}
            
            {currentUser.role === 'SUPERADMIN' && (
              <button 
                onClick={() => setMainView("SuperAdmin")}
                className={`flex-none px-4 py-2 text-sm font-medium rounded-md transition-colors flex items-center justify-center ${mainView === "SuperAdmin" ? 'bg-indigo-600 text-white shadow' : 'text-slate-400 hover:text-slate-200'}`}
              >
                <Settings size={16} className="mr-2" />
                Panel SaaS
              </button>
            )}

            {(currentUser.role === "ADMIN" || currentUser.role === "SUPERADMIN") && (
              <button 
                onClick={() => setMainView("Config")}
                className={`flex-none px-4 py-2 text-sm font-medium rounded-md transition-colors flex items-center justify-center ${mainView === "Config" ? 'bg-industrial-blue text-white shadow' : 'text-slate-400 hover:text-slate-200'}`}
              >
                <Settings size={16} className="mr-2" />
                Admin
              </button>
            )}
          </div>
          
          <div className="hidden md:flex items-center space-x-4">
            {offlineQueue.length > 0 && (
              <div className="flex items-center space-x-2 bg-slate-700 px-3 py-1 rounded-full border border-safety-orange/50">
                <span className="relative flex h-3 w-3">
                  <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-safety-orange opacity-75"></span>
                  <span className="relative inline-flex rounded-full h-3 w-3 bg-safety-orange"></span>
                </span>
                <span className="text-xs text-safety-orange font-medium">
                  {offlineQueue.length} Pendientes
                </span>
              </div>
            )}
            
            <div className={`flex items-center space-x-1 px-3 py-1 rounded-full text-xs font-semibold ${isOnline ? 'bg-green-900/50 text-green-400' : 'bg-red-900/50 text-red-400'}`}>
              {isOnline ? <Wifi size={14} /> : <WifiOff size={14} />}
            </div>
            
            {/* User Dropdown / Logout */}
            <div className="flex items-center pl-4 border-l border-slate-700">
              <div className="text-right mr-3 hidden lg:block">
                <p className="text-sm font-bold text-white">{currentUser.nombre}</p>
                <p className="text-xs text-slate-400">{currentUser.role}</p>
              </div>
              <button onClick={handleLogout} className="p-2 bg-slate-900 hover:bg-slate-700 text-slate-300 rounded-lg transition-colors border border-slate-700" title="Cerrar Sesión">
                <LogOut size={18} />
              </button>
            </div>
          </div>
        </div>
      </nav>"""

if bad_block in content:
    content = content.replace(bad_block, good_block)
    with open('src/app/page.tsx', 'w', encoding='utf-8') as f:
        f.write(content)
    print("Successfully replaced bad block!")
else:
    print("Could not find bad block!")
