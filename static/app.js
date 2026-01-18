// static/app.js - VidP Video Visualization Platform
// Application React complète avec tous les composants intégrés

const { useState, useEffect } = React;
const API_BASE_URL = '/api';

// ============================================================================
// LUCIDE ICONS COMPONENTS (Inline SVG)
// ============================================================================

const Search = (props) => (
  <svg {...props} xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <circle cx="11" cy="11" r="8"/>
    <path d="m21 21-4.3-4.3"/>
  </svg>
);

const Play = (props) => (
  <svg {...props} xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <polygon points="6 3 20 12 6 21 6 3"/>
  </svg>
);

const Clock = (props) => (
  <svg {...props} xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <circle cx="12" cy="12" r="10"/>
    <polyline points="12 6 12 12 16 14"/>
  </svg>
);

const HardDrive = (props) => (
  <svg {...props} xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <line x1="22" x2="2" y1="12" y2="12"/>
    <path d="M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/>
    <line x1="6" x2="6.01" y1="16" y2="16"/>
    <line x1="10" x2="10.01" y1="16" y2="16"/>
  </svg>
);

const Film = (props) => (
  <svg {...props} xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <rect width="18" height="18" x="3" y="3" rx="2"/>
    <path d="M7 3v18"/>
    <path d="M3 7.5h4"/>
    <path d="M3 12h18"/>
    <path d="M3 16.5h4"/>
    <path d="M17 3v18"/>
    <path d="M17 7.5h4"/>
    <path d="M17 16.5h4"/>
  </svg>
);

const Languages = (props) => (
  <svg {...props} xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d="m5 8 6 6"/>
    <path d="m4 14 6-6 2-3"/>
    <path d="M2 5h12"/>
    <path d="M7 2h1"/>
    <path d="m22 22-5-10-5 10"/>
    <path d="M14 18h6"/>
  </svg>
);

const PawPrint = (props) => (
  <svg {...props} xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <circle cx="11" cy="4" r="2"/>
    <circle cx="18" cy="8" r="2"/>
    <circle cx="20" cy="16" r="2"/>
    <path d="M9 10a5 5 0 0 1 5 5v3.5a3.5 3.5 0 0 1-6.84 1.045Q6.52 17.48 4.46 16.84A3.5 3.5 0 0 1 5.5 10Z"/>
  </svg>
);

const Calendar = (props) => (
  <svg {...props} xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M8 2v4"/>
    <path d="M16 2v4"/>
    <rect width="18" height="18" x="3" y="4" rx="2"/>
    <path d="M3 10h18"/>
  </svg>
);

const Grid = (props) => (
  <svg {...props} xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <rect width="7" height="7" x="3" y="3" rx="1"/>
    <rect width="7" height="7" x="14" y="3" rx="1"/>
    <rect width="7" height="7" x="14" y="14" rx="1"/>
    <rect width="7" height="7" x="3" y="14" rx="1"/>
  </svg>
);

const List = (props) => (
  <svg {...props} xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <line x1="8" x2="21" y1="6" y2="6"/>
    <line x1="8" x2="21" y1="12" y2="12"/>
    <line x1="8" x2="21" y1="18" y2="18"/>
    <line x1="3" x2="3.01" y1="6" y2="6"/>
    <line x1="3" x2="3.01" y1="12" y2="12"/>
    <line x1="3" x2="3.01" y1="18" y2="18"/>
  </svg>
);

const ChevronLeft = (props) => (
  <svg {...props} xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d="m15 18-6-6 6-6"/>
  </svg>
);

const Download = (props) => (
  <svg {...props} xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
    <polyline points="7 10 12 15 17 10"/>
    <line x1="12" x2="12" y1="15" y2="3"/>
  </svg>
);

// ============================================================================
// UTILITY FUNCTIONS
// ============================================================================

const formatDuration = (seconds) => {
  if (!seconds) return 'N/A';
  const mins = Math.floor(seconds / 60);
  const secs = Math.floor(seconds % 60);
  return `${mins}:${secs.toString().padStart(2, '0')}`;
};

const formatSize = (bytes) => {
  if (!bytes) return 'N/A';
  const mb = bytes / (1024 * 1024);
  return mb >= 1024 ? `${(mb / 1024).toFixed(2)} GB` : `${mb.toFixed(2)} MB`;
};

const formatDate = (dateString) => {
  if (!dateString) return 'N/A';
  return new Date(dateString).toLocaleDateString('fr-FR', {
    day: '2-digit',
    month: 'short',
    year: 'numeric'
  });
};

const formatDateTime = (dateString) => {
  if (!dateString) return 'N/A';
  return new Date(dateString).toLocaleDateString('fr-FR', {
    day: 'numeric',
    month: 'long',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  });
};

// ============================================================================
// VIDEO CARD COMPONENT
// ============================================================================

const VideoCard = ({ video, onClick }) => {
  return (
    <div 
      onClick={() => onClick(video)}
      className="bg-gray-800 rounded-lg overflow-hidden hover:bg-gray-750 transition-all cursor-pointer group"
    >
      <div className="relative aspect-video bg-gray-900 flex items-center justify-center overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-br from-purple-900/20 to-blue-900/20" />
        <Film className="w-16 h-16 text-gray-600 group-hover:text-purple-400 transition-colors" />
        <div className="absolute bottom-2 right-2 bg-black/80 px-2 py-1 rounded text-xs font-semibold">
          {formatDuration(video.duration)}
        </div>
        <div className="absolute inset-0 flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity bg-black/50">
          <Play className="w-12 h-12 text-white" fill="white" />
        </div>
        {video.status && video.status !== 'saved' && (
          <div className={`absolute top-2 left-2 px-2 py-1 rounded text-xs font-semibold ${
            video.status === 'processing' ? 'bg-yellow-900/80 text-yellow-400' :
            video.status === 'failed' ? 'bg-red-900/80 text-red-400' :
            'bg-gray-900/80 text-gray-400'
          }`}>
            {video.status}
          </div>
        )}
      </div>
      <div className="p-4">
        <h3 className="font-semibold text-white mb-2 line-clamp-2 group-hover:text-purple-400 transition-colors">
          {video.filename || 'Sans titre'}
        </h3>
        <div className="space-y-1.5 text-sm text-gray-400">
          <div className="flex items-center gap-2">
            <Clock className="w-4 h-4 flex-shrink-0" />
            <span>{formatDate(video.created_at)}</span>
          </div>
          {video.resolution && (
            <div className="flex items-center gap-2">
              <Film className="w-4 h-4 flex-shrink-0" />
              <span>{video.resolution}</span>
            </div>
          )}
          <div className="flex items-center gap-2">
            <HardDrive className="w-4 h-4 flex-shrink-0" />
            <span>{formatSize(video.file_size)}</span>
          </div>
          {video.language && (
            <div className="flex items-center gap-2">
              <Languages className="w-4 h-4 flex-shrink-0 text-purple-400" />
              <span className="text-purple-400 font-semibold">{video.language.toUpperCase()}</span>
            </div>
          )}
          {video.animals_detected && video.animals_detected.length > 0 && (
            <div className="flex items-center gap-2">
              <PawPrint className="w-4 h-4 flex-shrink-0 text-blue-400" />
              <span className="text-blue-400 font-semibold">{video.animals_detected.slice(0, 2).join(', ')}</span>
              {video.animals_detected.length > 2 && <span className="text-blue-400">+{video.animals_detected.length - 2}</span>}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

// ============================================================================
// VIDEO DETAIL COMPONENT
// ============================================================================

const VideoDetail = ({ video, onBack }) => {
  const [videoUrl, setVideoUrl] = useState(null);

  useEffect(() => {
    if (video && video.videoId) {
      setVideoUrl(`${API_BASE_URL}/stream/${video.videoId}`);
    }
  }, [video]);

  if (!video) return null;

  return (
    <div className="min-h-screen bg-gray-900">
      <div className="max-w-7xl mx-auto p-6">
        <button
          onClick={onBack}
          className="flex items-center gap-2 text-gray-400 hover:text-white mb-6 transition-colors"
        >
          <ChevronLeft className="w-5 h-5" />
          <span>Retour aux vidéos</span>
        </button>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Video Player Section */}
          <div className="lg:col-span-2 space-y-4">
            {videoUrl && (
              <div className="bg-black rounded-lg overflow-hidden aspect-video">
                <video 
                  controls 
                  className="w-full h-full"
                  src={videoUrl}
                >
                  Votre navigateur ne supporte pas la lecture vidéo.
                </video>
              </div>
            )}

            {/* Video Info */}
            <div className="bg-gray-800 rounded-lg p-6">
              <h1 className="text-2xl font-bold text-white mb-4">
                {video.filename || 'Sans titre'}
              </h1>
              
              <div className="flex items-center gap-4 text-sm text-gray-400 pb-4 border-b border-gray-700">
                <div className="flex items-center gap-2">
                  <Calendar className="w-4 h-4" />
                  <span>{formatDateTime(video.created_at)}</span>
                </div>
                <div className="flex items-center gap-2">
                  <Play className="w-4 h-4" />
                  <span className={`px-2 py-1 rounded text-xs font-semibold ${
                    video.status === 'saved' ? 'bg-green-900/50 text-green-400' :
                    video.status === 'processing' ? 'bg-yellow-900/50 text-yellow-400' :
                    'bg-red-900/50 text-red-400'
                  }`}>
                    {video.status}
                  </span>
                </div>
              </div>

              {video.language && (
                <div className="mt-4">
                  <h3 className="text-sm font-semibold text-gray-400 mb-2">Description</h3>
                  <p className="text-gray-300">
                    Vidéo traitée avec sous-titres incrustés. Langue détectée : <span className="text-purple-400 font-semibold">{video.language}</span>
                  </p>
                </div>
              )}
            </div>
          </div>

          {/* Sidebar */}
          <div className="space-y-4">
            {/* Technical Info */}
            <div className="bg-gray-800 rounded-lg p-6">
              <h2 className="text-lg font-bold text-white mb-4">Informations techniques</h2>
              <div className="space-y-3">
                <div>
                  <div className="text-xs text-gray-400 mb-1">Résolution</div>
                  <div className="text-white font-semibold">{video.resolution || 'N/A'}</div>
                </div>
                <div>
                  <div className="text-xs text-gray-400 mb-1">Durée</div>
                  <div className="text-white font-semibold">{formatDuration(video.duration)}</div>
                </div>
                <div>
                  <div className="text-xs text-gray-400 mb-1">Taille du fichier</div>
                  <div className="text-white font-semibold">{formatSize(video.file_size)}</div>
                </div>
                {/* <div>
                  <div className="text-xs text-gray-400 mb-1">ID Vidéo</div>
                  <div className="text-white font-mono text-xs break-all">{video.videoId || video.id}</div>
                </div> */}
                {/* {video.source_video_id && (
                  <div>
                    <div className="text-xs text-gray-400 mb-1">ID Source</div>
                    <div className="text-white font-mono text-xs break-all">{video.source_video_id}</div>
                  </div>
                )} */}
              </div>
            </div>

            {/* Language Info */}
            {video.detected_language && (
              <div className="bg-gray-800 rounded-lg p-6">
                <h2 className="text-lg font-bold text-white mb-4 flex items-center gap-2">
                  <Languages className="w-5 h-5 text-purple-400" />
                  Langue
                </h2>
                <div className="bg-purple-900/20 border border-purple-500/30 rounded-lg p-3">
                  <div className="text-purple-400 font-semibold text-lg">
                    {video.detected_language.toUpperCase()}
                  </div>
                  {/* <div className="text-gray-400 text-sm mt-1">
                     automatiquement
                  </div> */}
                </div>
              </div>
            )}

            {/* Animals Detected */}
            {video.animals_detected && video.animals_detected.length > 0 && (
              <div className="bg-gray-800 rounded-lg p-6">
                <h2 className="text-lg font-bold text-white mb-4 flex items-center gap-2">
                  <PawPrint className="w-5 h-5 text-blue-400" />
                  Animaux détectés
                </h2>
                <div className="flex flex-wrap gap-2">
                  {video.animals_detected.map((animal, index) => (
                    <span
                      key={index}
                      className="bg-blue-900/30 border border-blue-500/30 text-blue-400 px-3 py-1.5 rounded-full text-sm font-semibold"
                    >
                      {animal}
                    </span>
                  ))}
                </div>
              </div>
            )}

            {/* Download Button */}
            {/* <div className="bg-gray-800 rounded-lg p-6">
              <h2 className="text-lg font-bold text-white mb-4">Téléchargement</h2>
              <a
                href={`${API_BASE_URL}/download/${video.videoId || video.id}`}
                target="_blank"
                rel="noopener noreferrer"
                className="flex items-center justify-center gap-2 w-full bg-purple-600 hover:bg-purple-700 text-white font-semibold py-3 px-4 rounded-lg transition-colors"
              >
                <Download className="w-5 h-5" />
                <span>Télécharger la vidéo</span>
              </a>
            </div> */}
          </div>
        </div>
      </div>
    </div>
  );
};

// ============================================================================
// MAIN APP COMPONENT
// ============================================================================

const App = () => {
  const [videos, setVideos] = useState([]);
  const [filteredVideos, setFilteredVideos] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [viewMode, setViewMode] = useState('grid');
  const [selectedVideo, setSelectedVideo] = useState(null);
  const [statusFilter, setStatusFilter] = useState('all');

  useEffect(() => {
    fetchVideos();
  }, []);

  useEffect(() => {
    filterVideos();
  }, [videos, searchQuery, statusFilter]);

  const fetchVideos = async () => {
    try {
      setLoading(true);
      const response = await fetch(`${API_BASE_URL}/videos`);
      if (!response.ok) throw new Error('Erreur lors du chargement des vidéos');
      const data = await response.json();
      setVideos(data.videos || []);

      setError(null);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const filterVideos = () => {
    let filtered = [...videos];

    if (statusFilter !== 'all') {
      filtered = filtered.filter(v => v.status === statusFilter);
    }

    if (searchQuery.trim()) {
      const query = searchQuery.toLowerCase();
      filtered = filtered.filter(v => 
        v.filename?.toLowerCase().includes(query) ||
        v.language?.toLowerCase().includes(query) ||
        v.animals?.some(a => a.toLowerCase().includes(query))
      );
    }

    setFilteredVideos(filtered);
  };

  if (selectedVideo) {
    return <VideoDetail video={selectedVideo} onBack={() => setSelectedVideo(null)} />;
  }

  return (
    <div className="min-h-screen bg-gray-900">
      {/* Header */}
      <header className="bg-gray-800 border-b border-gray-700 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <Play className="w-8 h-8 text-purple-500" fill="currentColor" />
              <h1 className="text-2xl font-bold text-white">VidP Platform</h1>
            </div>
            <div className="flex-1 max-w-2xl mx-8">
              <div className="relative">
                <Search className="absolute left-4 top-1/2 transform -translate-y-1/2 text-gray-400 w-5 h-5" />
                <input
                  type="text"
                  placeholder="Rechercher par nom, langue ou animaux..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="w-full bg-gray-700 text-white pl-12 pr-4 py-3 rounded-lg focus:outline-none focus:ring-2 focus:ring-purple-500"
                />
              </div>
            </div>
            <div className="flex items-center gap-2">
              <button
                onClick={() => setViewMode('grid')}
                className={`p-2 rounded-lg transition-colors ${
                  viewMode === 'grid' ? 'bg-purple-600 text-white' : 'bg-gray-700 text-gray-400 hover:text-white'
                }`}
              >
                <Grid className="w-5 h-5" />
              </button>
              <button
                onClick={() => setViewMode('list')}
                className={`p-2 rounded-lg transition-colors ${
                  viewMode === 'list' ? 'bg-purple-600 text-white' : 'bg-gray-700 text-gray-400 hover:text-white'
                }`}
              >
                <List className="w-5 h-5" />
              </button>
            </div>
          </div>

          <div className="flex items-center gap-3 mt-4">
            <span className="text-sm text-gray-400">Filtrer:</span>
            {['all', 'saved', 'processing', 'failed'].map(status => (
              <button
                key={status}
                onClick={() => setStatusFilter(status)}
                className={`px-4 py-2 rounded-lg text-sm font-semibold transition-colors ${
                  statusFilter === status
                    ? 'bg-purple-600 text-white'
                    : 'bg-gray-700 text-gray-400 hover:text-white'
                }`}
              >
                {status === 'all' ? 'Toutes' : status}
              </button>
            ))}
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-6 py-8">
        {loading ? (
          <div className="flex items-center justify-center py-20">
            <div className="animate-spin rounded-full h-12 w-12 border-4 border-purple-500 border-t-transparent"></div>
          </div>
        ) : error ? (
          <div className="bg-red-900/20 border border-red-500/30 rounded-lg p-6 text-center">
            <p className="text-red-400 font-semibold">{error}</p>
            <button
              onClick={fetchVideos}
              className="mt-4 bg-red-600 hover:bg-red-700 text-white px-6 py-2 rounded-lg transition-colors"
            >
              Réessayer
            </button>
          </div>
        ) : filteredVideos.length === 0 ? (
          <div className="text-center py-20">
            <Film className="w-16 h-16 text-gray-600 mx-auto mb-4" />
            <p className="text-gray-400 text-lg">
              {searchQuery ? 'Aucune vidéo trouvée pour cette recherche' : 'Aucune vidéo disponible'}
            </p>
          </div>
        ) : (
          <>
            <div className="mb-6 flex items-center justify-between">
              <p className="text-gray-400">
                <span className="text-white font-semibold">{filteredVideos.length}</span> vidéo{filteredVideos.length > 1 ? 's' : ''}
              </p>
            </div>

            <div className={
              viewMode === 'grid'
                ? 'grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6'
                : 'space-y-4'
            }>
              {filteredVideos.map((video) => (
                <VideoCard
                  key={video.videoId || video.id}
                  video={video}
                  onClick={setSelectedVideo}
                />
              ))}
            </div>
          </>
        )}
      </main>
    </div>
  );
};

// ============================================================================
// RENDER APP
// ============================================================================

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(React.createElement(App));