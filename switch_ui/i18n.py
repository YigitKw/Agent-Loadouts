from __future__ import annotations

CATEGORY_TRANSLATIONS: dict[str, dict[str, str]] = {
    "Blender & 3D": {"tr": "Blender & 3D", "en": "Blender & 3D"},
    "Unity": {"tr": "Unity", "en": "Unity"},
    "AWS": {"tr": "AWS", "en": "AWS"},
    "Replica": {"tr": "Replica", "en": "Replica"},
    "Ponytail": {"tr": "Ponytail", "en": "Ponytail"},
    "Akademik & Analiz": {"tr": "Akademik & Analiz", "en": "Academic & Analysis"},
    "Çekirdek & Debug": {"tr": "Çekirdek & Debug", "en": "Core & Debugging"},
    "Diğer": {"tr": "Diğer", "en": "Other"},
}

PROFILE_TRANSLATIONS: dict[str, dict[str, str]] = {
    "gamedev-3d": {
        "tr": "Blender 3D üretim hattı, ışık/render, Tripo 3D ve Unity çekirdek araçlarıyla 3D oyun geliştirme.",
        "en": "3D game development with Blender asset pipelines, lighting/rendering, Tripo 3D, and Unity core tools.",
    },
    "gamedev-code": {
        "tr": "Unity C# oynanış, arayüz (UI), 3D fizik, yapay zeka navigasyon, URP/Shader, ses ve kod kalitesi.",
        "en": "Unity C# gameplay, UI, 3D physics, AI navigation, URP/Shaders, audio optimization, and code quality.",
    },
    "gamedev-2d": {
        "tr": "Sprite, Tilemap, Rule Tile, Pixel Perfect kamera ve 2D fizik ile 2D Unity oyun geliştirme.",
        "en": "2D Unity game development with sprites, tilemaps, rule tiles, pixel-perfect camera, and 2D physics.",
    },
    "gamedev-full": {
        "tr": "Kod ve 3D döngüleri için birleştirilmiş tam oyun geliştirme paketi (Blender 3D + Unity C#/URP).",
        "en": "Combined full game development suite for tight 3D-and-code loops (Blender 3D + Unity C#/URP).",
    },
    "general-dev": {
        "tr": "Genel yazılım mühendisliği: sistematik hata ayıklama, doğrulama, Ponytail kod inceleme ve mimari grafik.",
        "en": "General software engineering: systematic debugging, verification, Ponytail code quality, and architecture.",
    },
    "replica": {
        "tr": "Keşiften mimariye, tasarımdan canlı yayına 11 aşamalı uçtan uca uygulama klonlama iş akışı.",
        "en": "End-to-end 11-stage application cloning workflow from recon and architecture to launch and deploy.",
    },
    "academic": {
        "tr": "Akademik yazım doğallaştırma, belge optimizasyonu, Feynman tekniği ve çoklu bakış açısı analizi.",
        "en": "Academic writing humanization, document optimization, Feynman tutoring, and multi-perspective analysis.",
    },
    "minimal": {
        "tr": "Minimum bağlam yükü için yalnızca en temel 3 yazılım ve hata ayıklama becerisi.",
        "en": "Lightweight core engineering skills for minimal context window overhead.",
    },
    "all": {
        "tr": "Bilgisayarda kurulu olan çakışmasız tüm skill'leri (*) aynı anda aktif eder.",
        "en": "Activates all installed non-conflicted skills (*) simultaneously.",
    },
    "default": {
        "tr": "İlk kurulumda mevcut aktif yapılandırmanızdan otomatik oluşturulan başlangıç profili.",
        "en": "Initial starter profile automatically snapshotted from your existing active configuration.",
    },
    "finance": {
        "tr": "Finansal analiz, veri takibi ve yapılandırılmış akıl yürütme profili.",
        "en": "Financial analysis, data tracking, and structured reasoning profile.",
    },
    "social": {
        "tr": "Sosyal medya, içerik üretimi ve kalıcı bağlam hafızası profili.",
        "en": "Social media, content workflows, and persistent context memory profile.",
    },
    "aws": {
        "tr": "AWS bulut mimarisi, CDK, Serverless, IAM ve Amazon Bedrock geliştirme profili.",
        "en": "AWS cloud architecture, CDK, Serverless, IAM, and Amazon Bedrock development profile.",
    },
}

MCP_TRANSLATIONS: dict[str, dict[str, str]] = {
    "blender": {
        "tr": "Açık Blender sahnesinde doğrudan bpy Python kodu çalıştırır, sahne nesnelerini inceler, viewport görüntüsü alır ve Blender API dokümanı arar.",
        "en": "Executes bpy Python code directly inside a live Blender scene, inspects objects, captures viewport renders, and searches Blender API docs.",
    },
    "tripo": {
        "tr": "Tripo AI üzerinden metin veya görselden 3D model, PBR kaplama, akıllı low-poly, UV açma, otomatik iskelet (auto-rig) ve animasyon üretir.",
        "en": "Generates 3D meshes, PBR textures, smart low-poly topology, UVs, auto-rigging, and animations from text or images via Tripo AI.",
    },
    "context7": {
        "tr": "Üçüncü parti kütüphane ve oyun paketlerinin (UniTask, DOTween, Mirror, Next.js, React vb.) en güncel resmi dokümanlarını çeker.",
        "en": "Fetches up-to-date official documentation and code examples for third-party libraries, frameworks, and game packages.",
    },
    "memory": {
        "tr": "Sohbet oturumları arasında mimari kararları, proje notlarını ve varlık ilişkilerini saklayan yerel bilgi grafiği hafızası.",
        "en": "Persistent local knowledge-graph memory storing architectural decisions, project entities, and relations across chat sessions.",
    },
    "github": {
        "tr": "GitHub depoları, Pull Request'ler, Issue'lar, kod aramaları ve dal (branch) işlemleri için resmi MCP bağlantısı.",
        "en": "Official GitHub MCP integration for managing repositories, pull requests, issues, branches, and code searches.",
    },
    "sequential-thinking": {
        "tr": "Karmaşık problemleri adım adım düşünce zincirine bölen yardımcı araç (modern akıl yürüten modellerde çoğunlukla kapalı tutulabilir).",
        "en": "Step-by-step reflective thinking tool for breaking down multi-stage problems (usually optional on modern reasoning models).",
    },
    "filesystem": {
        "tr": "Belirlenen yerel klasörlerde güvenli dosya okuma, yazma, arama ve dizin listeleme erişimi sağlar.",
        "en": "Provides scoped local filesystem read, write, search, and directory listing operations.",
    },
    "playwright": {
        "tr": "Gerçek tarayıcı otomasyonu, uçtan uca web testi, ekran görüntüsü alma ve DOM etkileşimi sağlar.",
        "en": "Automates real web browsers for end-to-end UI testing, scraping, screenshots, and DOM interaction.",
    },
    "puppeteer": {
        "tr": "Headless Chrome üzerinden web sayfası gezinme, form doldurma ve ekran görüntüsü otomasyonu sağlar.",
        "en": "Drives Headless Chrome for web page navigation, form automation, and screenshot capture.",
    },
    "fetch": {
        "tr": "Web sayfalarını indirip yapay zekanın kolay okuyabileceği temiz Markdown metnine dönüştürür.",
        "en": "Fetches web URLs and converts HTML content into clean, agent-readable Markdown.",
    },
    "sqlite": {
        "tr": "Yerel SQLite veritabanlarında tablo şeması inceleme ve SQL sorguları çalıştırma imkanı verir.",
        "en": "Inspects table schemas and runs SQL queries against local SQLite databases.",
    },
    "postgres": {
        "tr": "PostgreSQL veritabanlarına bağlanarak şema keşfi ve güvenli SQL sorgulama sağlar.",
        "en": "Connects to PostgreSQL databases for schema inspection and SQL querying.",
    },
    "supabase": {
        "tr": "Supabase projeleri, Postgres tabloları, kimlik doğrulama (Auth), Edge Functions ve depolama yönetimi sağlar.",
        "en": "Manages Supabase projects, Postgres tables, authentication, Edge Functions, and storage.",
    },
    "aws-mcp": {
        "tr": "AWS bulut kaynakları, CDK, CloudFormation, Serverless, IAM ve Bedrock işlemleri için resmi AWS Agent Toolkit MCP bağlantısı.",
        "en": "Official AWS Agent Toolkit MCP integration for AWS cloud resources, CDK, CloudFormation, Serverless, IAM, and Bedrock.",
    },
    "brave-search": {
        "tr": "Brave Search API üzerinden güncel web ve haber araması yapar.",
        "en": "Performs live web and news searches powered by the Brave Search API.",
    },
    "notion": {
        "tr": "Notion çalışma alanındaki sayfaları, veritabanlarını ve görevleri okur, arar ve günceller.",
        "en": "Reads, searches, creates, and updates pages and databases in your Notion workspace.",
    },
    "linear": {
        "tr": "Linear üzerindeki görevleri (issue), projeleri ve sprint döngülerini sorgular ve günceller.",
        "en": "Queries, creates, and updates issues, projects, and cycles in Linear.",
    },
    "slack": {
        "tr": "Slack kanallarındaki mesajları okur, arama yapar ve bildirim gönderir.",
        "en": "Searches channels, reads threads, and posts messages in Slack workspaces.",
    },
}

SKILL_TRANSLATIONS: dict[str, dict[str, str]] = {
    "blender-core": {
        "tr": "Blender 5.2+ için temel bpy ve MCP (execute_blender_code) kurallarını, bağlam geçersiz kılma (context override) yöntemlerini ve sürüm uyumluluğunu tanımlar.",
        "en": "Core bpy scripting rules, MCP execute_blender_code conventions, context overrides, and Blender 5.2+ API compatibility.",
    },
    "blender-asset-qa": {
        "tr": "Oyun motoruna aktarmadan önce z-fighting, ters yüzey normalleri, non-manifold geometri, UV taşmaları, kemik ağırlıkları ve materyal hatalarını denetleyen kalite kontrol kapısı.",
        "en": "Mandatory asset quality-assurance gate checking for z-fighting, flipped normals, non-manifold edges, UV overlaps, unassigned weights, and broken materials.",
    },
    "blender-hardsurface-modeling": {
        "tr": "Silah, araç, mekanik parça ve sert yüzeyli prop'lar için kaba bloklamadan detaya (blockout-to-detail) tahribatsız (non-destructive) modifier modelleme akışı.",
        "en": "Blockout-to-detail hard-surface modeling workflow using non-destructive bevel/boolean modifier stacks for weapons, vehicles, and props.",
    },
    "blender-retopology-uv": {
        "tr": "Yüksek poligonlu sculpt veya yapay zeka (AI) modellerini temiz oyun topolojisine dönüştürme, UV kesim (seam) açma, texel yoğunluğu eşitleme ve Lightmap UV2 paketleme.",
        "en": "Converts dense sculpts or AI meshes into clean game topology with proper seam placement, UV unwrapping, consistent texel density, and Lightmap UV2 packing.",
    },
    "blender-pbr-materials": {
        "tr": "Fiziksel tabanlı (Metallic/Roughness) PBR materyal kuralları, Principled BSDF kurulumu, sRGB/Non-Color renk uzayı doğrulaması ve ORM kanal paketleme.",
        "en": "Physically based Metallic/Roughness material authoring, Principled BSDF node setup, sRGB vs Non-Color validation, and ORM channel packing for game engines.",
    },
    "blender-texture-baking": {
        "tr": "Cycles üzerinden yüksek poligondan düşük poligona (high-to-low) Normal, Ambient Occlusion, Curvature, Color ID ve prosedürel materyal doku fırınlama (bake) işlemleri.",
        "en": "Cycles high-to-low poly texture baking for Normal, Ambient Occlusion, Curvature, Color ID maps, and baking procedural node graphs to image textures.",
    },
    "blender-character-rigging": {
        "tr": "Rigify metarig kurulumu, standart kemik isimlendirme, IK/FK kontrolleri, skinning/weight-paint düzeltmeleri ve Unity/Unreal uyumlu oyun iskeleti hazırlama.",
        "en": "Character rigging with Rigify metarigs, bone naming conventions, IK/FK controls, clean skinning/weight painting, and Unity/Unreal-ready game skeletons.",
    },
    "blender-game-optimization": {
        "tr": "Hedef platform üçgen ve draw-call bütçeleri, otomatik/manuel LOD zincirleri, materyal ve doku atlası birleştirme ve basit fizik çarpışma (collision proxy) üretimi.",
        "en": "Optimizes 3D assets for target triangle/draw-call budgets with LOD chains, texture atlasing/trim sheets, material consolidation, and simplified collision proxies.",
    },
    "blender-export-pipelines": {
        "tr": "Unity, Unreal, Godot, Web (GLB) ve Roblox için birim ölçeği (scale), eksen yönelimi (-Z/+Y) ve animasyon klipleri doğrulanmış FBX/glTF/USD dışa aktarma hattı.",
        "en": "Verified FBX, glTF/GLB, and USD export pipelines for Unity, Unreal, Godot, Web, and Roblox with correct unit scale, axis orientation, and animation settings.",
    },
    "blender-scene-setup": {
        "tr": "Gerçek dünya metre ölçeği, stüdyo koleksiyon hiyerarşisi, standart ön ek isimlendirmeleri (SM_/SK_/M_/T_), pivot/origin noktaları ve asset kütüphanesi düzeni.",
        "en": "Configures real-world metric scale, studio collection hierarchy, naming prefixes (SM_/SK_/M_/T_), clean pivot origins, and Blender Asset Browser structure.",
    },
    "blender-environment-kits": {
        "tr": "Heightmap tabanlı arazi üretimi, erozyon, Unity uyumlu 16-bit RAW heightmap/splatmap çıktısı, Poisson biyom dağılımı (scatter) ve tam oturan modüler çevre kitleri.",
        "en": "Builds heightmap terrains, erosion, Unity 16-bit heightmap/splat exports, Poisson biome scattering, and grid-snapped modular environment kits.",
    },
    "blender-lighting-lookdev": {
        "tr": "3 noktalı stüdyo aydınlatması, HDRI çevre ışığı, fiziksel ışık birimleri (Lumen/Watt), kamera alan derinliği (DOF), sonsuz fon (cyclorama) ve turntable sunumu.",
        "en": "Sets up 3-point studio lighting, HDRI environments, physical light units, camera depth-of-field, cyclorama backdrops, and asset lookdev turntables.",
    },
    "blender-time-of-day": {
        "tr": "Şafak, öğlen, gün batımı ve ay ışığı aydınlatma senaryoları; fiziksel yükseklik sisi, hacimsel ışık hüzmeleri (god rays) ve stilize atmosfer kurulumu.",
        "en": "Creates dawn, noon, golden-hour, and night/moonlight moods with physical height fog, volumetric god rays, and stylized atmospheric lighting.",
    },
    "blender-rendering": {
        "tr": "Cycles, EEVEE ve Workbench render kalite profilleri, GPU hızlandırma, denoising, AgX renk yönetimi, Blender 5.x Compositor düğümleri ve toplu render.",
        "en": "Configures Cycles, EEVEE, and Workbench render profiles, GPU denoising, AgX color management, Blender 5.x compositor graphs, and batch rendering.",
    },
    "tripo-studio-mcp": {
        "tr": "Tripo Studio MCP üzerinden metin veya referans görselden 3D model üretimi, PBR doku kaplama, low-poly remesh, otomatik rigleme ve animasyon görevlerini yönetir.",
        "en": "Drives Tripo Studio MCP workflows for text/image-to-3D generation, PBR texturing, smart low-poly remeshing, auto-rigging, and animation task tracking.",
    },
    "unity-cli": {
        "tr": "Komut satırından (`unity` CLI) Unity Editor sürümlerini, lisansları, projeleri, sahneleri, derlemeleri (build), testleri ve sürüme özel Unity API dokümanlarını yönetir.",
        "en": "Controls Unity Editors and projects from the command line (`unity` CLI): installs, builds, tests, scene edits, C# execution, and version-matched API docs.",
    },
    "unity-pipeline": {
        "tr": "`com.unity.pipeline` paketi üzerinden açık olan Unity Editor veya geliştirici Player'ına bağlanarak kod derleme, canlı C# çalıştırma, Play Mode testi ve ekran görüntüsü alma sağlar.",
        "en": "Drives a live running Unity Editor or dev Player via `com.unity.pipeline` to compile, evaluate C#, hot-reload methods, enter Play Mode, and capture screenshots.",
    },
    "light-scene": {
        "tr": "Unity sahnelerinin aydınlatmasını sıfırdan kurar, hatalı/pahalı ışıkları onarır, lightmap bake ayarlarını yapar veya sahne atmosferini ve zaman döngüsünü yeniler.",
        "en": "Sets up, repairs, bakes, and restyles Unity scene lighting—from initial lights and GI baking to mood changes, time-of-day transitions, and light performance.",
    },
    "urp-postprocessing": {
        "tr": "Universal Render Pipeline (URP) Volume çerçevesiyle Bloom, Tonemapping, Depth of Field, Color Adjustments gibi ekran efektlerini kurar ve görünmeme sorunlarını çözer.",
        "en": "Configures and debugs URP post-processing using the Volume framework (Bloom, Tonemapping, Depth of Field, Vignette) and fixes overrides that fail to render.",
    },
    "unity-package-management": {
        "tr": "Editor dışından UPM (`manifest.json`), resmi kayıt defteri, Git URL veya yerel disk üzerinden Unity paketlerini ekler, kaldırır, günceller ve uyumlu paket seçer.",
        "en": "Adds, removes, upgrades, and discovers Unity Package Manager (UPM) packages cleanly via CLI and manifest configuration.",
    },
    "new-unity-project": {
        "tr": "Oyun konsepti, hedef platform, render hattı (URP), kaynak kontrolü (Git) ve temel paketlerle temiz yapılandırılmış yeni bir Unity projesi başlatır.",
        "en": "Guides creating a new Unity project with clean architecture, target platform setup, render pipeline configuration, version control, and essential packages.",
    },
    "craft-game-floors": {
        "tr": "Prototip aşamasındaki bir Unity oyununu oynanabilir ve bitmiş hale getirir: çekirdek oyun döngüsü, görsel bütünlük, ışık, vuruş hissi (juice), ses, menüler ve kayıt sistemi.",
        "en": "Turns a bare Unity prototype into a playable, cohesive game slice with a complete core loop, consistent visuals, lighting, game feel (juice), audio, menus, and saves.",
    },
    "create-ui": {
        "tr": "Projenin mevcut arayüz altyapısına (UI Toolkit, uGUI veya Editor IMGUI) sadık kalarak oyun içi HUD, menü ve özel Unity Editor pencereleri tasarlar ve kodlar.",
        "en": "Builds, styles, and debugs Unity runtime HUDs, menus, and custom Editor windows in UI Toolkit, uGUI, or IMGUI matching the project's existing UI stack.",
    },
    "optimize-audio": {
        "tr": "Ses kliplerinin Load Type (Decompress on Load / Compressed in Memory / Streaming), sıkıştırma kodeği, örnekleme hızı, 3D mono zorlaması ve Audio Mixer CPU maliyetini optimize eder.",
        "en": "Reduces Unity audio RAM and CPU overhead by tuning clip Load Types, compression formats, sample rates, 3D force-to-mono settings, and Audio Mixer performance.",
    },
    "validate-urp-render-graph-renderer-feature": {
        "tr": "Unity 6 URP Render Graph API kullanan özel `ScriptableRendererFeature` sınıflarını kaynak bağlama, materyal yönetimi, pass yapısı ve bellek güvenliği açısından denetler.",
        "en": "Audits Unity 6 URP `ScriptableRendererFeature` implementations using the Render Graph API for resource wiring, pass execution order, and best practices.",
    },
    "shader-graph-create-custom-node": {
        "tr": "HLSL fonksiyon kodlarından yansıma (reflection) yöntemiyle Shader Graph içinde doğrudan kullanılabilen özel düğümler (Custom Node) üretir.",
        "en": "Generates custom Shader Graph nodes from HLSL source code via function reflection so custom shader logic integrates cleanly into node graphs.",
    },
    "fix-3d-physics-collisions": {
        "tr": "3D PhysX çarpışma hatalarını (`OnCollisionEnter`/`OnTriggerEnter` tetiklenmemesi, hızlı nesnelerin iç içe geçmesi, ıskalayan Raycast'ler ve `MeshCollider` sorunları) teşhis edip çözer.",
        "en": "Diagnoses and fixes 3D PhysX bugs: `OnCollisionEnter`/`OnTriggerEnter` not firing, fast objects tunneling through walls, missed raycasts, and `MeshCollider` issues.",
    },
    "initialize-ai-navigation": {
        "tr": "Unity AI Navigation paketiyle `NavMeshSurface` fırınlama, `NavMeshAgent` hareketi, dinamik engeller (`NavMeshObstacle`), zıplama bağlantıları (`NavMeshLink`) ve devriye rotaları kurar.",
        "en": "Configures Unity AI Navigation including `NavMeshSurface` baking, `NavMeshAgent` pathfinding, dynamic obstacles, off-mesh links, and patrol behaviors.",
    },
    "route-audio-to-mixer-groups": {
        "tr": "Sahne ve prefab'lardaki `AudioSource` bileşenlerini çaldıkları ses türüne (SFX, Müzik, Ortam, UI, Diyalog) göre sınıflandırıp doğru `AudioMixerGroup` kanallarına bağlar.",
        "en": "Classifies `AudioSource` components across scenes and prefabs by sound role (SFX, Music, Ambience, UI, Voice) and routes them into the proper `AudioMixerGroup`.",
    },
    "optimize-text-mesh-pro": {
        "tr": "TextMeshPro font asset yığınları, çok dilli (CJK) yedek atlaslar, dinamik/statik SDF kalitesi, dünya uzayı (world-space) metin maliyeti ve bellek/build boyutunu optimize eder.",
        "en": "Optimizes TextMeshPro font asset stacks, fallback atlases, SDF rendering quality, world-space text draw calls, runtime memory, and build size.",
    },
    "project-auditor-fixes": {
        "tr": "Unity Project Auditor taraması çalıştırarak bulunan C# tahsisat (GC alloc), pahalı API çağrısı, asset ayarı ve proje yapılandırma sorunlarını güvenli küçük gruplar halinde düzeltir.",
        "en": "Runs Unity Project Auditor scans and resolves reported C# allocations, expensive API calls, asset import issues, and project settings in small verifiable batches.",
    },
    "generate-editor-search-query": {
        "tr": "Sahne içindeki GameObject'leri, bileşen özelliklerini, eksik referansları veya diskteki asset'leri anında filtrelemek için gelişmiş Unity Search (`Ctrl+K`) sorguları üretir.",
        "en": "Builds advanced Unity Editor Search queries and opens the Search window to filter assets, scene GameObjects, component properties, and object references.",
    },
    "migrate-birp-to-urp": {
        "tr": "Eski Built-in Render Pipeline (BiRP) kullanan Unity projelerini, materyalleri, özel shader'ları, ışıkları ve kamera ayarlarını güvenli şekilde URP'ye taşır.",
        "en": "Migrates Unity projects from the legacy Built-in Render Pipeline (BiRP) to Universal Render Pipeline (URP), converting materials, lights, cameras, and shaders.",
    },
    "create-2d-physics": {
        "tr": "Unity 2D fizik dünyası için `Rigidbody2D`, `Collider2D` türleri, `PhysicsMaterial2D`, platform efektörleri (`Effector2D`) ve katman çarpışma matrisini kurar.",
        "en": "Sets up Unity 2D physics systems using `Rigidbody2D`, `Collider2D` shapes, 2D effectors, joints, physics materials, and layer collision matrices.",
    },
    "configure-2d-pixel-perfect": {
        "tr": "Piksel sanatlı 2D oyunlarda titreme ve bozulmayı önlemek için `PixelPerfectCamera`, referans çözünürlük, PPU (Pixels Per Unit) ve sprite filtreleme ayarlarını yapılandırır.",
        "en": "Configures Unity 2D `PixelPerfectCamera`, reference resolutions, Pixels Per Unit (PPU) alignment, and point-filtered sprite settings to eliminate pixel jitter.",
    },
    "create-tile-palette-or-rule-tiles": {
        "tr": "2D seviye tasarımı için `Tilemap` ızgaraları, `Tile Palette` fırçaları ve komşu karelere göre otomatik kenar/köşe seçen `RuleTile` varlıkları oluşturur.",
        "en": "Creates 2D Tilemaps, Tile Palettes, and neighbor-aware `RuleTile` assets for fast, automated 2D level painting.",
    },
    "manage-sprite-atlas": {
        "tr": "2D oyunlarda draw-call sayısını düşürmek ve bellek kullanımını dengelemek için `SpriteAtlas` paketleme gruplarını, sıkıştırma ve padding ayarlarını yönetir.",
        "en": "Creates and tunes Unity `SpriteAtlas` assets to batch 2D draw calls, prevent bleeding with proper padding, and control texture memory per platform.",
    },
    "sprite-editor": {
        "tr": "Sprite sayfalarını (spritesheet) otomatik veya ızgara bazlı dilimleme, pivot noktası hizalama, 9-slice kenarlık tanımlama ve özel fizik çarpışma dış hatlarını düzenler.",
        "en": "Slices spritesheets, adjusts pivot alignment, defines 9-slice UI borders, and customizes physics outlines via Unity Sprite Editor metadata.",
    },
    "sprite-segment-3x3grid": {
        "tr": "Kullanıcı arayüzü panelleri ve ölçeklenebilir kutular için görselleri 3x3 ızgara mantığıyla 9-slice parçalarına ayırır ve kenar esneme sınırlarını hazırlar.",
        "en": "Segments UI panels and scalable 2D frames on a 3x3 grid for clean 9-slice rendering without corner distortion.",
    },
    "build-multiplayer-game": {
        "tr": "Netcode for GameObjects / Unity Multiplayer servisleriyle ağ topolojisi, oyuncu senkronizasyonu (`NetworkVariable`, RPC), lobi/relay bağlantısı ve otorite mimarisini kurar.",
        "en": "Architects Unity multiplayer games with Netcode, state synchronization (`NetworkVariable`, RPCs), lobby/relay matchmaking, and client/server authority.",
    },
    "build-live-game": {
        "tr": "Canlı servis (LiveOps) oyunları için uzaktan yapılandırma (Remote Config), oyun içi ekonomi, bulut kayıt (Cloud Save) ve sezonluk içerik güncelleme altyapısını kurar.",
        "en": "Sets up Unity LiveOps backend features including Remote Config, virtual economies, Cloud Save, and live content configuration.",
    },
    "setup-vivox-voice-chat": {
        "tr": "Çok oyunculu oyunlarda takım içi veya 3D konumsal (positional) sesli ve yazılı sohbet için Unity Vivox SDK kurulumunu ve kanal yönetimini yapar.",
        "en": "Integrates Unity Vivox SDK for multiplayer team voice/text channels, 3D positional proximity voice chat, and mute/volume controls.",
    },
    "implement-in-app-purchases": {
        "tr": "Unity IAP paketiyle tüketilebilir, kalıcı ve abonelik tabanlı uygulama içi satın alma akışlarını, mağaza kataloglarını ve makbuz doğrulamasını entegre eder.",
        "en": "Implements Unity In-App Purchasing (IAP) for consumable, non-consumable, and subscription products with store catalog setup and purchase restoration.",
    },
    "levelplay-unity-integration": {
        "tr": "Mobil oyun gelir화가 (monetizasyon) için Unity LevelPlay ödüllü video (rewarded), geçiş (interstitial) ve banner reklam SDK entegrasyonunu kurar.",
        "en": "Integrates Unity LevelPlay ad mediation SDK for rewarded video, interstitial, and banner ad placements in mobile games.",
    },
    "instrument-game-telemetry": {
        "tr": "Oyuncu davranışı, bölüm geçme oranları, ekonomi dengesi ve çökme hunilerini izlemek için özel analitik ve telemetri olaylarını (events) oyuna yerleştirir.",
        "en": "Instruments custom Unity Analytics and telemetry events to track player progression funnels, economy balance, and session health.",
    },
    "manage-cloud-build": {
        "tr": "Unity Cloud Build (Build Automation) üzerinde çoklu platform otomatik derleme hedeflerini, ortam değişkenlerini ve dağıtım kancalarını yapılandırır.",
        "en": "Configures Unity Cloud Build targets, automated build triggers, credentials, and multi-platform artifact pipelines.",
    },
    "localize-unity-project": {
        "tr": "Unity Localization paketiyle String Table ve Asset Table kurulumu yaparak oyun metinlerini, UI elemanlarını, sesleri ve görselleri çok dilli hale getirir.",
        "en": "Sets up the Unity Localization package with String Tables, Asset Tables, locale selectors, and dynamic localized UI bindings.",
    },
    "create-xr": {
        "tr": "OpenXR ve XR Interaction Toolkit kullanarak VR/AR başlıkları için kamera rig, el/kontrolcü etkileşimi, ışınlanma (locomotion) ve konfor ayarlarını kurar.",
        "en": "Configures VR/AR projects using OpenXR and XR Interaction Toolkit, including XR Origin rigs, hand/controller grab interactions, and locomotion.",
    },
    "import-and-optimize-cad-models": {
        "tr": "Endüstriyel CAD/BIM dosyalarını Unity'ye aktarırken tessellation yoğunluğu, hiyerarşi birleştirme, LOD üretimi ve poligon düşürme işlemlerini yönetir.",
        "en": "Imports heavy engineering CAD/BIM assemblies into Unity with controlled tessellation, hierarchy merging, decimation, and LOD generation.",
    },
    "transform-cli": {
        "tr": "Unity Asset Transformer CLI aracını kullanarak 3D ve CAD varlıklarını toplu halde (batch) optimize eden ve oyun motoruna hazırlayan komut satırı boru hatları kurar.",
        "en": "Automates batch 3D and CAD asset optimization, format conversion, and decimation pipelines using the Unity Asset Transformer CLI.",
    },
    "optimize-web": {
        "tr": "Unity Web (WebGL / WebGPU) çıktılarında indirme boyutunu, Brotli sıkıştırmasını, WASM bellek tavanını, gölgelendirici derleme takılmalarını ve ilk açılış süresini iyileştirir.",
        "en": "Optimizes Unity WebGL/Web builds for smaller Brotli bundle size, lower WASM memory footprint, faster startup times, and smooth browser frame pacing.",
    },
    "build-gtk": {
        "tr": "Unity Graph Toolkit (GTK) kullanarak düğüm tabanlı (node-graph) özel Unity Editor araçları ve görsel akış düzenleyicileri geliştirir.",
        "en": "Builds node-graph Unity Editor tools and visual authoring workflows using Unity Graph Toolkit (GTK).",
    },
    "systematic-debugging": {
        "tr": "Herhangi bir hata veya test başarısızlığında rastgele düzeltme denemek yerine önce kök nedeni izole eden 4 aşamalı bilimsel hata ayıklama disiplini uygular.",
        "en": "Enforces a 4-phase root-cause debugging discipline (reproduce, isolate, trace, verify) before proposing any fix—eliminating guesswork.",
    },
    "verification-before-completion": {
        "tr": "Bir işi 'tamamlandı' veya 'çözüldü' diye raporlamadan hemen önce derleme/test komutlarını canlı çalıştırıp çıktısını kanıt olarak doğrulamayı zorunlu tutar.",
        "en": "Requires running fresh verification commands (tests, builds, linters) and confirming actual output evidence before claiming any task is complete.",
    },
    "ponytail": {
        "tr": "Aşırı mühendisliği (over-engineering) ve gereksiz soyutlamaları önleyen 'tembel kıdemli geliştirici' modu: problemi tam çözen en küçük, en temiz değişiklik ve tek okumada anlaşılan yanıt.",
        "en": "Pragmatic senior-developer mode (YAGNI): writes the smallest, cleanest change that fully solves the problem without bloat or premature abstraction.",
    },
    "ponytail-review": {
        "tr": "Yalnızca diff'e değil bağlı tüm koda bakarak mantık doğruluğu, güvenlik, gerçek yük altında dayanıklılık, performans ve gereksiz satırları sade bir dille inceleyen kod inceleme becerisi.",
        "en": "Deep code quality review checking logic correctness, security, load resilience, test coverage, performance, and unnecessary lines across connected code.",
    },
    "ponytail-audit": {
        "tr": "Kod tabanının tamamını tarayarak mimari karmaşıklık, kırılgan bağımlılıklar, güvenlik riskleri ve bakım darboğazları için önceliklendirilmiş denetim raporu çıkarır.",
        "en": "Performs a repository-wide technical and architectural audit surfacing fragile dependencies, security risks, and maintainability bottlenecks.",
    },
    "ponytail-debt": {
        "tr": "Projede biriken teknik borçları (ölü kod, kopyala-yapıştır bloklar, aşırı şişmiş sınıflar) tespit edip getiri/maliyet oranına göre temizleme sırasına koyar.",
        "en": "Identifies accumulated technical debt—dead code, duplication, and God classes—and ranks cleanup tasks by engineering ROI.",
    },
    "ponytail-gain": {
        "tr": "Yapılan sadeleştirme veya refactor çalışmasının ardından kod satırı, karmaşıklık ve performans kazanımlarını somut metriklerle ölçüp özetler.",
        "en": "Measures and summarizes concrete complexity, line-count, and performance gains achieved after a refactoring or cleanup pass.",
    },
    "ponytail-help": {
        "tr": "Ponytail kod kalitesi ailesindeki tüm komutların, sadeleştirme seviyelerinin (`lite`, `full`, `ultra`) ve inceleme iş akışlarının hızlı kullanım rehberini sunar.",
        "en": "Quick reference guide for the Ponytail skill suite, explaining minimalism levels (`lite`, `full`, `ultra`) and review commands.",
    },
    "graphify": {
        "tr": "Kod tabanını ve belgeleri kalıcı bir bilgi grafiğine (`graphify-out/`) dönüştürerek tüm dosyaları okumadan çok düşük token maliyetiyle mimari ilişki ve yol sorgulaması yapar.",
        "en": "Builds and queries a persistent codebase knowledge graph (`graphify-out/`) to trace file relationships, God nodes, and architecture with minimal tokens.",
    },
    "replica-recon": {
        "tr": "Hedef uygulamanın ekranlarını, kullanıcı akışlarını, temel değer önerisini ve özellik matrisini analiz ederek klonlama keşif raporu çıkarır.",
        "en": "Analyzes a target product's core features, user journeys, UI patterns, and value proposition to produce a structured recon blueprint.",
    },
    "replica-architect": {
        "tr": "Keşif raporuna dayanarak teknoloji yığınını (stack), klasör yapısını, veritabanı şemasını ve API sözleşmelerini içeren teknik mimariyi tasarlar.",
        "en": "Designs the full technical architecture, tech stack, directory structure, database schema, and API contracts for the target application.",
    },
    "replica-design": {
        "tr": "Renk paleti, tipografi, bileşen kütüphanesi, boşluk kuralları ve duyarlı (responsive) ekran düzenlerinden oluşan UI/UX tasarım sistemini kurar.",
        "en": "Establishes the UI/UX design system—color tokens, typography, reusable component specs, and responsive screen layouts.",
    },
    "replica-build": {
        "tr": "Tasarım sistemi ve mimari plana göre frontend arayüzünü, durum yönetimini (state) ve çekirdek kullanıcı etkileşimlerini adım adım kodlar.",
        "en": "Implements the frontend views, interactive components, routing, and client-side state step by step from the architecture spec.",
    },
    "replica-backend": {
        "tr": "Sunucu tarafı API uçlarını, veritabanı modellerini, kimlik doğrulama (Auth), yetkilendirme ve iş mantığı servislerini inşa eder.",
        "en": "Builds backend API endpoints, database migrations, authentication, authorization, and core server business logic.",
    },
    "replica-test": {
        "tr": "Kritik kullanıcı akışları ve API uçları için birim, entegrasyon ve uçtan uca (E2E) doğrulama testlerini yazar ve çalıştırır.",
        "en": "Writes and executes unit, integration, and end-to-end tests covering critical user flows and backend endpoints.",
    },
    "replica-diff": {
        "tr": "Hedef uygulama ile geliştirilen sürümü özellik, arayüz detayı ve kenar durumlar (edge-case) bazında karşılaştırıp eksik kalan noktaları listeler.",
        "en": "Compares the built application against the target product feature-by-feature to surface missing UX details and edge-case gaps.",
    },
    "replica-entrepreneur": {
        "tr": "Ürünü salt bir klon olmaktan çıkarıp farklılaştırıcı özellik, fiyatlandırma katmanları, hedef niş pazar ve gelir modelini kurgular.",
        "en": "Shapes product differentiation, pricing tiers, target niche positioning, and monetization strategy beyond a raw 1:1 clone.",
    },
    "replica-brand": {
        "tr": "Özgün ürün adı, slogan, marka sesi, logo/ikon yönü ve açılış sayfası (landing page) metinlerinden oluşan marka kimliğini üretir.",
        "en": "Crafts an original brand identity including naming, tagline, voice guidelines, visual direction, and landing-page copy.",
    },
    "replica-launch": {
        "tr": "Yayın öncesi kalite kontrol listesini, SEO/OG etiketlerini, ürün tanıtım görsellerini ve Product Hunt / sosyal medya lansman paketini hazırlar.",
        "en": "Prepares the pre-launch checklist, SEO/OpenGraph metadata, demo assets, and launch announcements.",
    },
    "replica-deploy": {
        "tr": "Ortam değişkenleri, veritabanı bağlantıları, CI/CD hattı ve alan adı ayarlarıyla uygulamayı canlı (production) sunucuya güvenli şekilde dağıtır.",
        "en": "Configures production environment variables, CI/CD workflows, hosting, and health checks for live deployment.",
    },
    "feynman": {
        "tr": "Karmaşık konuları Richard Feynman tekniğiyle sıfır jargon ve günlük analojilerle öğretir; kullanıcıya geri anlattırarak bilgi boşluklarını puanlayıp kapatır.",
        "en": "Teaches complex topics using the Feynman Technique—plain-language analogies, interactive teach-back prompts, gap detection, and mastery scoring.",
    },
    "contrarian": {
        "tr": "Önemli mimari veya ürün kararlarında bilinçli muhalif (şeytanın avukatı) rolü üstlenir: pre-mortem hata senaryoları, karşı argümanı güçlendirme (steel-man) ve ikinci derece etkileri analiz eder.",
        "en": "Acts as a structured devil's advocate for plans and decisions using pre-mortems, steel-manning opposing views, and second-order consequence analysis.",
    },
    "llm-council": {
        "tr": "Zorlu problemlerde birbirinden bağımsız uzman perspektifleri üretir, argümanları çapraz eleştiriden geçirir ve tek bir dengeli sentez kararda birleştirir.",
        "en": "Runs a multi-perspective expert deliberation protocol—independent viewpoints, blind peer critique, and a synthesized final recommendation.",
    },
    "academic-humanizer": {
        "tr": "Akademik makale, tez ve raporlardaki kalıplaşmış yapay zeka ifadelerini temizleyerek kaynak sadakatini bozmadan doğal, akıcı ve insan kaleminden çıkmış akademik üsluba kavuşturur.",
        "en": "Refines academic papers, theses, and technical prose by removing stiff AI phrasing while preserving scholarly rigor, citations, and exact meaning.",
    },
    "document-optimizer": {
        "tr": "PDF, DOCX, PPTX, XLSX ve zengin belgeleri MarkItDown kullanarak yapay zekanın düşük token maliyetiyle okuyabileceği temiz Markdown metnine dönüştürür.",
        "en": "Converts PDF, DOCX, PPTX, XLSX, and rich documents into clean, token-efficient Markdown using MarkItDown.",
    },
}
