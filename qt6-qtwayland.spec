# Note on packaging .cmake files for plugins:
# Base Qt6${component}Config.cmake file includes all existing Qt6${component}_*Plugin.cmake
# files, which trigger check for presence of plugin module in filesystem.
# Thus, for plugins separated into subpackages, we package plugins .cmake file
# together with module, and the rest of .cmake files in appropriate -devel subpackage.
#
# TODO:
# - lipi bcond/BRs?
# - -doc/-doc-qch mess: make packages per library (then split qt6-doc and qt6-doc-qch) or per submodule (like in qt5)?
# - move files out of Qt6Qml/Qt6Qml-devel to packages they belong to
# - build qtopenapi component (BR: maven)
#
# Conditional build:
# -- build targets
%bcond_without	doc				# Documentation
# -- features
%bcond_without	cups				# CUPS printing support
%bcond_with	directfb			# DirectFB platform support
%bcond_without	egl				# EGL (EGLFS, minimal EGL) platform support
%bcond_with	fbx				# Autodesk FBX SDK support (proprietary)
%bcond_without	gtk				# GTK+ theme integration
%bcond_without	kerberos5			# KRB5 GSSAPI Support
%bcond_without	kms				# KMS platform support
%bcond_without	libinput			# libinput support
%bcond_with	opengl_desktop			# Use "desktop" OpenGL API
%bcond_without	openxr				# XR devices support
%bcond_with	gles				# Use OpenGL ES API
%bcond_without	pch				# pch (pre-compiled headers) in qmake
%bcond_without	statx				# build without statx()
%bcond_with	systemd				# logging to journald
%bcond_without	tslib				# tslib support
# -- databases
%bcond_without	mysql				# MySQL plugin
%bcond_without	odbc				# unixODBC plugin
%bcond_without	pgsql				# PostgreSQL plugin
%bcond_without	sqlite3				# SQLite3 plugin
%bcond_without	ibase				# ibase (InterBase/Firebird) plugin
%bcond_with	ibmdb2				# IBM DB2 support
%bcond_with	oci				# OCI (Oracle) support
# -- SIMD CPU instructions
%bcond_with	sse2				# use SSE2 instructions
%bcond_with	sse3				# use SSE3 instructions (since: Intel middle Pentium4, AMD Athlon64)
%bcond_with	ssse3				# use SSSE3 instructions (Intel since Core2, Via Nano)
%bcond_with	sse41				# use SSE4.1 instructions (Intel since middle Core2)
%bcond_with	sse42				# use SSE4.2 instructions (the same)
%bcond_with	avx				# use AVX instructions (Intel since Sandy Bridge, AMD since Bulldozer)
%bcond_with	avx2				# use AVX2 instructions (Intel since Haswell)
# -- build system
%bcond_with	samurai				# use ninja instead of samurai
%bcond_with	bootstrap			# bootstrap build

%ifnarch %{ix86} %{x8664} x32 sparc sparcv9 alpha ppc
%undefine	with_ibase
%endif
%ifarch	athlon
%define		with_3dnow	1
%endif
%ifarch athlon pentium3 pentium4 %{x8664} x32
%define		with_mmx	1
%endif
%ifarch pentium4 %{x8664} x32
%define		with_sse2	1
%endif
# QTBUG-36129
%ifnarch %{arm} aarch64
%define		with_red_reloc	1
%endif
%ifarch %{x86_with_sse} %{arm_with_neon}
%define		with_simd	1
%endif
%define		specflags	%{!?with_simd:-DDISABLE_SIMD -DPFFFT_SIMD_DISABLE}

# cmake autogen (moc/uic/rcc) spawns many threads per job; on high-core
# machines this exhausts RLIMIT_NPROC and aborts the build. Cap to 16.
%define		_smp_ncpus_max	16

%define		icu_abi		78
%define		next_icu_abi	%(echo $((%{icu_abi} + 1)))

%if %{without opengl_desktop} && %{without gles}
%ifarch %{arm} aarch64
%define		with_gles		1
%else
%define		with_opengl_desktop	1
%endif
%endif

%ifarch %{x8664} aarch64 armv7hl armv7hnl pentium4
%define		with_qml_jit	1
%endif

Summary:	Qt6 Wayland Libraries
Summary(pl.UTF-8):	Biblioteki Qt6 Wayland
Name:		qt6-qtwayland
Version:	6.12.1
Release:	0.1
License:	LGPL v3 or GPL v2 or GPL v3 or commercial
Group:		X11/Libraries
Source0:	https://download.qt.io/official_releases/qt/6.12/%{version}/submodules/qtwayland-everywhere-src-%{version}.tar.xz
# Source0-md5:	4797d6bf138590ee735d702c2f873cdf
URL:		https://www.qt.io/
%{?with_directfb:BuildRequires:	DirectFB-devel}
BuildRequires:	EGL-devel
%{?with_ibase:BuildRequires:	Firebird-devel}
BuildRequires:	GConf2-devel
%if %{with kms}
BuildRequires:	Mesa-libgbm-devel
%endif
BuildRequires:	OpenGL-devel
%if %{with kms} || %{with gles}
BuildRequires:	OpenGLESv2-devel
%endif
%{?with_gles:BuildRequires:	OpenGLESv3-devel}
%{?with_openxr:BuildRequires:	OpenXR-devel >= 1.0.29}
BuildRequires:	Vulkan-Loader-devel
BuildRequires:	alsa-lib-devel
BuildRequires:	at-spi2-core-devel
BuildRequires:	bluez-libs-devel
# qdoc
BuildRequires:	clang-devel
BuildRequires:	cmake >= 3.22
%{?with_cups:BuildRequires:	cups-devel >= 1.4}
BuildRequires:	dbus-devel >= 1.2
BuildRequires:	double-conversion-devel
%{?with_fbx:BuildRequires:	fbxsdk-devel}
BuildRequires:	ffmpeg-devel
BuildRequires:	flite-devel
BuildRequires:	fontconfig-devel
BuildRequires:	freetype-devel >= 2.2.0
%{?with_pch:BuildRequires:	gcc >= 5:4.0}
BuildRequires:	gdb
BuildRequires:	glib2-devel >= 1:2.32.0
BuildRequires:	grpc-devel
BuildRequires:	gstreamer-devel >= 1.0
BuildRequires:	gstreamer-gl-devel >= 1.0
BuildRequires:	gstreamer-plugins-bad-devel >= 1.0
BuildRequires:	gstreamer-plugins-base-devel >= 1.0
%{?with_gtk:BuildRequires:	gtk+3-devel >= 3.6}
BuildRequires:	gypsy-devel
BuildRequires:	harfbuzz-devel >= 4.3.0
BuildRequires:	harfbuzz-subset-devel >= 4.3.0
%{?with_kerberos5:BuildRequires:	heimdal-devel}
BuildRequires:	hunspell-devel
%{?with_ibmdb2:BuildRequires:	ibm-db2-clidriver-devel}
BuildRequires:	jasper-devel
BuildRequires:	lcms2-devel
BuildRequires:	libb2-devel
%if %{with kms}
BuildRequires:	libdrm-devel
%endif
# see dependency on libicu version below
BuildRequires:	libicu-devel < %{next_icu_abi}
BuildRequires:	libicu-devel >= %{icu_abi}
%{?with_libinput:BuildRequires:	libinput-devel}
BuildRequires:	libjpeg-devel
BuildRequires:	libmng-devel
BuildRequires:	libpng-devel >= 2:1.6.0
BuildRequires:	libstdc++-devel >= 6:10
BuildRequires:	liburing-devel
BuildRequires:	libva-devel
BuildRequires:	libwebp-devel
BuildRequires:	libxcb-devel >= 1.12
BuildRequires:	libxml2-devel
BuildRequires:	minizip-devel
BuildRequires:	mtdev-devel
%{?with_mysql:BuildRequires:	mysql-devel}
%{!?with_samurai:BuildRequires:	ninja >= 1.7.2}
BuildRequires:	openssl-devel >= 1.1.1
BuildRequires:	opus-devel >= 1.3.1
%{?with_oci:BuildRequires:	oracle-instantclient-devel}
BuildRequires:	pciutils-devel
BuildRequires:	pcre2-16-devel >= 10.20
BuildRequires:	pcsc-lite-devel
BuildRequires:	pipewire-devel >= 0.3
BuildRequires:	pkgconfig
BuildRequires:	poppler-cpp-devel
%{?with_pgsql:BuildRequires:	postgresql-devel}
BuildRequires:	protobuf-c-devel
BuildRequires:	protobuf-devel
BuildRequires:	pulseaudio-devel
BuildRequires:	python3 >= 1:3.8
BuildRequires:	python3-devel-tools
BuildRequires:	python3-html5lib
BuildRequires:	python3-modules >= 1:3.8
BuildRequires:	re2-devel >=  20230601
BuildRequires:	rpm-build >= 4.6
BuildRequires:	rpmbuild(macros) >= 2.047
%{?with_samurai:BuildRequires:	samurai}
BuildRequires:	sed >= 4.0
BuildRequires:	snappy-devel
BuildRequires:	speech-dispatcher-devel
%{?with_sqlite3:BuildRequires:	sqlite3-devel}
%{?with_systemd:BuildRequires:	systemd-devel}
BuildRequires:	tar >= 1:1.22
%{?with_tslib:BuildRequires:	tslib-devel}
BuildRequires:	udev-devel
%{?with_odbc:BuildRequires:	unixODBC-devel >= 2.3.0}
BuildRequires:	wayland-devel >= 1.15
BuildRequires:	xcb-util-cursor-devel >= 0.1.1
BuildRequires:	xcb-util-devel >= 0.1.1
BuildRequires:	xcb-util-image-devel >= 0.3.9
BuildRequires:	xcb-util-keysyms-devel >= 0.3.9
BuildRequires:	xcb-util-renderutil-devel >= 0.3.9
BuildRequires:	xcb-util-wm-devel >= 0.3.9
BuildRequires:	xorg-lib-libICE-devel
BuildRequires:	xorg-lib-libSM-devel
BuildRequires:	xorg-lib-libX11-devel
BuildRequires:	xorg-lib-libXcursor-devel
BuildRequires:	xorg-lib-libXext-devel
BuildRequires:	xorg-lib-libXfixes-devel
BuildRequires:	xorg-lib-libXi-devel
BuildRequires:	xorg-lib-libXinerama-devel
BuildRequires:	xorg-lib-libXrandr-devel
BuildRequires:	xorg-lib-libXrender-devel >= 0.6
BuildRequires:	xorg-lib-libxkbcommon-devel >= 0.9.0
BuildRequires:	xorg-lib-libxkbcommon-x11-devel >= 0.9.0
BuildRequires:	xz
BuildRequires:	zlib-devel >= 1.0.8
BuildRequires:	zstd-devel >= 1.3
BuildRequires:	Qt6WaylandClient-devel
BuildRoot:	%{tmpdir}/%{name}-%{version}-root-%(id -u -n)

%define		_enable_debug_packages	0

%define		filterout	-flto

%define		qt6dir		%{_libdir}/qt6

%description
Qt6 Wayland Libraries.

%description -l pl.UTF-8
Biblioteki Qt6 Wayland.

%package -n Qt6Wayland
Summary:	Common files for Qt6 Wayland
Summary(pl.UTF-8):	Wspólne pliki dla Qt6 Wayland
Group:		Libraries
Requires:	Qt6Core = %{version}
Requires:	Qt6WaylandClient = %{version}

%description -n Qt6Wayland
Common files for Qt6 Wayland.

%description -n Qt6Wayland -l pl.UTF-8
Wspólne pliki dla Qt6 Wayland.

%package -n Qt6Wayland-devel
Summary:	Common development files for Qt6 Wayland
Summary(pl.UTF-8):	Wspólne pliki programistyczne dla Qt6 Wayland
Group:		Development/Libraries
Requires:	Qt6Core-devel = %{version}
Requires:	Qt6WaylandClient-devel = %{version}
Requires:	Qt6Wayland = %{version}

%description -n Qt6Wayland-devel
Common development files for Qt6 Wayland.

%description -n Qt6Wayland-devel -l pl.UTF-8
Wspólne pliki programistyczne dla Qt6 Wayland.

%package -n Qt6WaylandCompositor
Summary:	The Qt6 WaylandCompositor library
Summary(pl.UTF-8):	Biblioteka Qt6 WaylandCompositor
Group:		Libraries
Requires:	Qt6Core = %{version}
Requires:	Qt6Gui = %{version}
Requires:	Qt6Qml = %{version}
Requires:	Qt6Quick = %{version}
Requires:	Qt6Wayland = %{version}
Requires:	wayland >= 1.15
Requires:	xorg-lib-libxkbcommon >= 0.9.0

%description -n Qt6WaylandCompositor
Qt6 WaylandCompositor library enables the creation of Wayland
compositors using Qt and QtQuick.

%description -n Qt6WaylandCompositor -l pl.UTF-8
Biblioteka Qt6 WaylandCompositor pozwala na tworzenie kompozytorów
Wayland przy użyciu bibliotek Qt i QtQuick.

%package -n Qt6WaylandCompositor-devel
Summary:	Qt6 WaylandCompositor library - development files
Summary(pl.UTF-8):	Biblioteka Qt6 WaylandCompositor - pliki programistyczne
Group:		Development/Libraries
Requires:	OpenGL-devel
Requires:	Qt6Core-devel = %{version}
Requires:	Qt6Gui-devel = %{version}
Requires:	Qt6Network-devel = %{version}
Requires:	Qt6Qml-devel = %{version}
Requires:	Qt6Quick-devel = %{version}
Requires:	Qt6Wayland-devel = %{version}
Requires:	Qt6WaylandCompositor = %{version}
Requires:	wayland-devel >= 1.4.0
Requires:	xorg-lib-libxkbcommon-devel >= 0.9.0

%description -n Qt6WaylandCompositor-devel
Qt6 WaylandCompositor library - development files.

%description -n Qt6WaylandCompositor-devel -l pl.UTF-8
Biblioteka Qt6 WaylandCompositor - pliki programistyczne.

%package -n Qt6WaylandCompositor-doc
Summary:	Qt6 Wayland documentation in HTML format
Summary(pl.UTF-8):	Dokumentacja do bibliotek Qt6 Wayland w formacie HTML
Group:		Documentation
Requires:	qt6-doc-common = %{version}
BuildArch:	noarch

%description -n Qt6WaylandCompositor-doc
Qt6 Wayland documentation in HTML format.

%description -n Qt6WaylandCompositor-doc -l pl.UTF-8
Dokumentacja do bibliotek Qt6 Wayland w formacie HTML.

%package -n Qt6WaylandCompositor-doc-qch
Summary:	Qt6 Wayland documentation in QCH format
Summary(pl.UTF-8):	Dokumentacja do bibliotek Qt6 Wayland w formacie QCH
Group:		Documentation
Requires:	qt6-doc-common = %{version}
BuildArch:	noarch

%description -n Qt6WaylandCompositor-doc-qch
Qt6 Wayland documentation in QCH format.

%description -n Qt6WaylandCompositor-doc-qch -l pl.UTF-8
Dokumentacja do bibliotek Qt6 Wayland w formacie QCH.

%prep
%setup -q -n qtwayland-everywhere-src-%{version}

%build
# Make sure arg-less sub-invocations will follow our parallel build setting
export CMAKE_BUILD_PARALLEL_LEVEL="%__jobs"
%{?with_samurai:export SAMUFLAGS="%{_smp_mflags}"}
export VERBOSE=1
export CFLAGS="%{rpmcflags}"
export CXXFLAGS="%{rpmcxxflags}"
export LDFLAGS="%{rpmldflags}"

%cmake -B build \
	-GNinja \
	%{?with_ibmdb2:-DDB2_INCLUDE_DIR=%{_libdir}/clidriver/include} \
	-DBUILD_SHARED_LIBS=ON \
	-DBUILD_WITH_PCH=%{__ON_OFF pch} \
	%{?with_samurai:-DCMAKE_MAKE_PROGRAM:FILEPATH=/usr/bin/samu} \
	-DCMAKE_INSTALL_PREFIX=%{_prefix} \
	-DINSTALL_ARCHDATADIR=%{qt6dir} \
	-DINSTALL_BINDIR=%{qt6dir}/bin \
	-DINSTALL_LIBDIR=%{_libdir} \
	-DINSTALL_LIBEXECDIR=%{qt6dir}/libexec \
	-DINSTALL_DATADIR=%{_datadir}/qt6 \
	-DINSTALL_DOCDIR=%{_docdir}/qt6-doc \
	-DINSTALL_INCLUDEDIR=%{_includedir}/qt6 \
	-DINSTALL_EXAMPLESDIR=%{_examplesdir}/qt6 \
	-DINSTALL_MKSPECSDIR=%{qt6dir}/mkspecs \
	-DINSTALL_PLUGINSDIR=%{qt6dir}/plugins \
	-DINSTALL_QMLDIR=%{qt6dir}/qml \
	-DINSTALL_SYSCONFDIR=%{_sysconfdir}/qt6 \
	-DINSTALL_TRANSLATIONSDIR=%{_datadir}/qt6/translations \
	%{?with_samurai:-DNinja_EXECUTABLE:FILEPATH=/usr/bin/samu} \
	%{?with_oci:-DOracle_INCLUDE_DIR=%{_includedir}/oracle/client} \
	-DQT_BUILD_EXAMPLES=OFF \
	-DQT_DISABLE_RPATH=TRUE \
	-DQT_FEATURE_accessibility=ON \
	-DQT_FEATURE_avx2=%{__ON_OFF avx2} \
	-DQT_FEATURE_avx=%{__ON_OFF avx} \
	-DQT_FEATURE_cups=%{__ON_OFF cups} \
	-DQT_FEATURE_dbus_linked=ON \
	-DQT_FEATURE_directfb=%{__ON_OFF directfb} \
	-DQT_FEATURE_eglfs=%{__ON_OFF egl} \
	-DQT_FEATURE_enable_new_dtags=ON \
	-DQT_FEATURE_fontconfig=ON \
	-DQT_FEATURE_glib=ON \
	-DQT_FEATURE_gtk3=%{__ON_OFF gtk} \
	-DQT_FEATURE_icu=ON \
	-DQT_FEATURE_journald=%{__ON_OFF systemd} \
	-DQT_FEATURE_kms=%{__ON_OFF kms} \
	-DQT_FEATURE_libinput=%{__ON_OFF libinput} \
	-DQT_FEATURE_opengl_desktop=%{__ON_OFF opengl_desktop} \
	-DQT_FEATURE_opengles2=%{__ON_OFF gles} \
	-DQT_FEATURE_openssl_linked=ON \
	-DQT_FEATURE_qml_jit=%{__ON_OFF qml_jit} \
	-DQT_FEATURE_quick3dxr_openxr=%{__ON_OFF openxr} \
	-DQT_FEATURE_reduce_relocations=%{__ON_OFF red_reloc} \
	-DQT_FEATURE_relocatable=OFF \
	-DQT_FEATURE_rpath=OFF \
	-DQT_FEATURE_separate_debug_info=OFF \
	-DQT_FEATURE_sql_db2=%{__ON_OFF ibmdb2} \
	-DQT_FEATURE_sql_ibase=%{__ON_OFF ibase} \
	-DQT_FEATURE_sql_mysql=%{__ON_OFF mysql} \
	-DQT_FEATURE_sql_oci=%{__ON_OFF oci} \
	-DQT_FEATURE_sql_odbc=%{__ON_OFF odbc} \
	-DQT_FEATURE_sql_psql=%{__ON_OFF pgsql} \
	-DQT_FEATURE_sql_sqlite=%{__ON_OFF sqlite3} \
	-DQT_FEATURE_sse2=%{__ON_OFF sse2} \
	-DQT_FEATURE_sse3=%{__ON_OFF sse3} \
	-DQT_FEATURE_sse4_1=%{__ON_OFF sse41} \
	-DQT_FEATURE_sse4_2=%{__ON_OFF sse42} \
	-DQT_FEATURE_ssse3=%{__ON_OFF ssse3} \
	-DQT_FEATURE_statx=%{__ON_OFF statx} \
	-DQT_FEATURE_system_doubleconversion=ON \
	-DQT_FEATURE_system_freetype=ON \
	-DQT_FEATURE_system_harfbuzz=ON \
	-DQT_FEATURE_system_jpeg=ON \
	-DQT_FEATURE_system_libjpeg=ON \
	-DQT_FEATURE_system_libpng=ON \
	%{?with_openxr:-DQT_FEATURE_system_openxr=ON} \
	-DQT_FEATURE_system_pcre2=ON \
	-DQT_FEATURE_system_png=ON \
	-DQT_FEATURE_system_sqlite=ON \
	-DQT_FEATURE_system_zlib=ON \
	-DQT_FEATURE_tslib=%{__ON_OFF tslib} \
	-DQT_FEATURE_use_gold_linker=ON \
	-DQT_FEATURE_xcb=ON \
	-DQT_FEATURE_xcb_sm=ON \
	-DQT_FEATURE_xkbcommon=ON \
	-DQT_GENERATE_SBOM:BOOL=OFF

%{__cmake} --build build --verbose %{_smp_mflags}

%if %{with doc}
%{__cmake} --build build --target docs --verbose %{_smp_mflags}
%endif

%install
rm -rf $RPM_BUILD_ROOT
install -d $RPM_BUILD_ROOT{%{_sysconfdir}/qt6,%{_bindir},%{_pkgconfigdir},%{qt6dir}/libexec}

DESTDIR=$RPM_BUILD_ROOT %{__cmake} --install build/

%if %{with doc}
DESTDIR=$RPM_BUILD_ROOT %{__cmake} --build build/ --target install_docs
%endif

# kill unnecessary -L%{_libdir} from *.prl, *.pc
%{__sed} -i -e "s,-L%{_libdir} \?,,g" \
	$RPM_BUILD_ROOT%{_libdir}/*.prl \
	$RPM_BUILD_ROOT%{_pkgconfigdir}/*.pc

install -d $RPM_BUILD_ROOT%{_examplesdir}/qt6
for dir in qt* ; do
	[ -d $dir/examples ] || continue
	mkdir -p $RPM_BUILD_ROOT%{_examplesdir}/qt6/$dir
	cp -a $dir/examples/* $RPM_BUILD_ROOT%{_examplesdir}/qt6/$dir/
done

%clean
rm -rf $RPM_BUILD_ROOT

%post	-n Qt6WaylandCompositor -p /sbin/ldconfig
%postun	-n Qt6WaylandCompositor -p /sbin/ldconfig

%files -n Qt6Wayland
%defattr(644,root,root,755)
%{qt6dir}/plugins/wayland-decoration-client/libadwaita.so
%{qt6dir}/plugins/wayland-shell-integration/libivi-shell.so
%{qt6dir}/plugins/wayland-shell-integration/libqt-shell.so

%dir %{qt6dir}/qml/QtWayland
%dir %{qt6dir}/qml/QtWayland/Client
%dir %{qt6dir}/qml/QtWayland/Client/TextureSharing
%{qt6dir}/qml/QtWayland/Client/TextureSharing/libwaylandtexturesharingplugin.so
%{qt6dir}/qml/QtWayland/Client/TextureSharing/plugins.qmltypes
%{qt6dir}/qml/QtWayland/Client/TextureSharing/qmldir

%files -n Qt6Wayland-devel
%defattr(644,root,root,755)
%{_libdir}/cmake/Qt6BuildInternals/StandaloneTests/QtWaylandTestsConfig.cmake
%{_libdir}/cmake/Qt6/FindWaylandkms.cmake
%{_libdir}/cmake/Qt6Gui/Qt6QWaylandAdwaitaDecorationPlugin*.cmake
%{_libdir}/cmake/Qt6Gui/Qt6QWaylandIviShellIntegrationPlugin*.cmake
%{_libdir}/cmake/Qt6Gui/Qt6QWaylandQtShellIntegrationPlugin*.cmake
%{_libdir}/cmake/Qt6Qml/QmlPlugins/Qt6WaylandTextureSharing*.cmake
%{_libdir}/cmake/Qt6WaylandClientFeaturesPrivate
%{qt6dir}/mkspecs/modules/qt_lib_waylandclientfeatures_private.pri
%{qt6dir}/modules/WaylandClientFeaturesPrivate.json

%files -n Qt6WaylandCompositor
%defattr(644,root,root,755)
%{_libdir}/libQt6WaylandCompositor.so.*.*.*
%ghost %{_libdir}/libQt6WaylandCompositor.so.6
%{_libdir}/libQt6WaylandCompositorIviapplication.so.*.*.*
%ghost %{_libdir}/libQt6WaylandCompositorIviapplication.so.6
%{_libdir}/libQt6WaylandCompositorPresentationTime.so.*.*.*
%ghost %{_libdir}/libQt6WaylandCompositorPresentationTime.so.6
%{_libdir}/libQt6WaylandCompositorWLShell.so.*.*.*
%ghost %{_libdir}/libQt6WaylandCompositorWLShell.so.6
%{_libdir}/libQt6WaylandCompositorXdgShell.so.*.*.*
%ghost %{_libdir}/libQt6WaylandCompositorXdgShell.so.6
%{_libdir}/libQt6WaylandEglCompositorHwIntegration.so.*.*.*
%ghost %{_libdir}/libQt6WaylandEglCompositorHwIntegration.so.6
%dir %{qt6dir}/plugins/wayland-graphics-integration-server
%{qt6dir}/plugins/wayland-graphics-integration-server/libqt-wayland-compositor-dmabuf-server-buffer.so
%{qt6dir}/plugins/wayland-graphics-integration-server/libqt-wayland-compositor-drm-egl-server-buffer.so
%{qt6dir}/plugins/wayland-graphics-integration-server/libqt-wayland-compositor-linux-dmabuf-unstable-v1.so
%{qt6dir}/plugins/wayland-graphics-integration-server/libqt-wayland-compositor-linux-dmabuf-v1.so
%{qt6dir}/plugins/wayland-graphics-integration-server/libqt-wayland-compositor-shm-emulation-server.so
%{qt6dir}/plugins/wayland-graphics-integration-server/libqt-wayland-compositor-vulkan-server.so
%{qt6dir}/plugins/wayland-graphics-integration-server/libqt-wayland-compositor-wayland-egl.so
%{qt6dir}/plugins/wayland-graphics-integration-server/libqt-wayland-compositor-wayland-eglstream-controller.so
%dir %{qt6dir}/qml/QtWayland/Compositor
%{qt6dir}/qml/QtWayland/Compositor/libqwaylandcompositorplugin.so
%{qt6dir}/qml/QtWayland/Compositor/qmldir
%{qt6dir}/qml/QtWayland/Compositor/WaylandCompositor.qmltypes
%dir %{qt6dir}/qml/QtWayland/Compositor/TextureSharingExtension
%{qt6dir}/qml/QtWayland/Compositor/qmlfiles
%{qt6dir}/qml/QtWayland/Compositor/TextureSharingExtension/libwaylandtexturesharingextensionplugin.so
%{qt6dir}/qml/QtWayland/Compositor/TextureSharingExtension/plugins.qmltypes
%{qt6dir}/qml/QtWayland/Compositor/TextureSharingExtension/qmldir
%dir %{qt6dir}/qml/QtWayland/Compositor/IviApplication
%{qt6dir}/qml/QtWayland/Compositor/IviApplication/libwaylandcompositoriviapplicationplugin.so
%{qt6dir}/qml/QtWayland/Compositor/IviApplication/plugins.qmltypes
%{qt6dir}/qml/QtWayland/Compositor/IviApplication/qmldir
%dir %{qt6dir}/qml/QtWayland/Compositor/PresentationTime
%{qt6dir}/qml/QtWayland/Compositor/PresentationTime/libwaylandcompositorpresentationtimeplugin.so
%{qt6dir}/qml/QtWayland/Compositor/PresentationTime/plugins.qmltypes
%{qt6dir}/qml/QtWayland/Compositor/PresentationTime/qmldir
%dir %{qt6dir}/qml/QtWayland/Compositor/QtShell
%{qt6dir}/qml/QtWayland/Compositor/QtShell/libwaylandcompositorqtshellplugin.so
%{qt6dir}/qml/QtWayland/Compositor/QtShell/plugins.qmltypes
%{qt6dir}/qml/QtWayland/Compositor/QtShell/qmldir
%dir %{qt6dir}/qml/QtWayland/Compositor/WlShell
%{qt6dir}/qml/QtWayland/Compositor/WlShell/libwaylandcompositorwlshellplugin.so
%{qt6dir}/qml/QtWayland/Compositor/WlShell/plugins.qmltypes
%{qt6dir}/qml/QtWayland/Compositor/WlShell/qmldir
%dir %{qt6dir}/qml/QtWayland/Compositor/XdgShell
%{qt6dir}/qml/QtWayland/Compositor/XdgShell/libwaylandcompositorxdgshellplugin.so
%{qt6dir}/qml/QtWayland/Compositor/XdgShell/plugins.qmltypes
%{qt6dir}/qml/QtWayland/Compositor/XdgShell/qmldir

%files -n Qt6WaylandCompositor-devel
%defattr(644,root,root,755)
%{_libdir}/libQt6WaylandCompositor.so
%{_libdir}/libQt6WaylandCompositorIviapplication.so
%{_libdir}/libQt6WaylandCompositorPresentationTime.so
%{_libdir}/libQt6WaylandCompositorWLShell.so
%{_libdir}/libQt6WaylandCompositorXdgShell.so
%{_libdir}/libQt6WaylandEglCompositorHwIntegration.so
%{_libdir}/libQt6WaylandCompositor.prl
%{_libdir}/libQt6WaylandCompositorIviapplication.prl
%{_libdir}/libQt6WaylandCompositorPresentationTime.prl
%{_libdir}/libQt6WaylandCompositorWLShell.prl
%{_libdir}/libQt6WaylandCompositorXdgShell.prl
%{_libdir}/libQt6WaylandEglCompositorHwIntegration.prl
%{_includedir}/qt6/QtWaylandCompositor
%{_includedir}/qt6/QtWaylandCompositorIviapplication
%{_includedir}/qt6/QtWaylandCompositorPresentationTime
%{_includedir}/qt6/QtWaylandCompositorWLShell
%{_includedir}/qt6/QtWaylandCompositorXdgShell
%{_includedir}/qt6/QtWaylandEglCompositorHwIntegration
%{_pkgconfigdir}/Qt6WaylandCompositor.pc
%{_pkgconfigdir}/Qt6WaylandCompositorIviapplication.pc
%{_pkgconfigdir}/Qt6WaylandCompositorPresentationTime.pc
%{_pkgconfigdir}/Qt6WaylandCompositorWLShell.pc
%{_pkgconfigdir}/Qt6WaylandCompositorXdgShell.pc
%{_libdir}/cmake/Qt6WaylandCompositor
%{_libdir}/cmake/Qt6WaylandCompositorPrivate
%{_libdir}/cmake/Qt6WaylandCompositorIviapplication
%{_libdir}/cmake/Qt6WaylandCompositorIviapplicationPrivate
%{_libdir}/cmake/Qt6WaylandCompositorPresentationTime
%{_libdir}/cmake/Qt6WaylandCompositorPresentationTimePrivate
%{_libdir}/cmake/Qt6WaylandCompositorWLShell
%{_libdir}/cmake/Qt6WaylandCompositorWLShellPrivate
%{_libdir}/cmake/Qt6WaylandCompositorXdgShell
%{_libdir}/cmake/Qt6WaylandCompositorXdgShellPrivate
%{_libdir}/cmake/Qt6WaylandEglCompositorHwIntegrationPrivate
%{_libdir}/cmake/Qt6Qml/QmlPlugins/Qt6WaylandCompositor*.cmake
%{_libdir}/cmake/Qt6Qml/QmlPlugins/Qt6qwaylandcompositorplugin*.cmake
%{qt6dir}/metatypes/qt6waylandcompositor_metatypes.json
%{qt6dir}/metatypes/qt6waylandcompositoriviapplication_metatypes.json
%{qt6dir}/metatypes/qt6waylandcompositorpresentationtime_metatypes.json
%{qt6dir}/metatypes/qt6waylandcompositorwlshell_metatypes.json
%{qt6dir}/metatypes/qt6waylandcompositorxdgshell_metatypes.json
%{qt6dir}/metatypes/qt6waylandeglcompositorhwintegrationprivate_metatypes.json
%{qt6dir}/mkspecs/modules/qt_lib_waylandcompositor.pri
%{qt6dir}/mkspecs/modules/qt_lib_waylandcompositor_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_waylandcompositoriviapplication.pri
%{qt6dir}/mkspecs/modules/qt_lib_waylandcompositoriviapplication_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_waylandcompositorpresentationtime.pri
%{qt6dir}/mkspecs/modules/qt_lib_waylandcompositorpresentationtime_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_waylandcompositorwlshell.pri
%{qt6dir}/mkspecs/modules/qt_lib_waylandcompositorwlshell_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_waylandcompositorxdgshell.pri
%{qt6dir}/mkspecs/modules/qt_lib_waylandcompositorxdgshell_private.pri
%{qt6dir}/mkspecs/modules/qt_lib_wayland_egl_compositor_hw_integration_private.pri
%{qt6dir}/modules/WaylandCompositor.json
%{qt6dir}/modules/WaylandCompositorIviapplication.json
%{qt6dir}/modules/WaylandCompositorPresentationTime.json
%{qt6dir}/modules/WaylandCompositorWLShell.json
%{qt6dir}/modules/WaylandCompositorXdgShell.json
%{qt6dir}/modules/WaylandEglCompositorHwIntegrationPrivate.json

%if %{with doc}
%files -n Qt6WaylandCompositor-doc
%defattr(644,root,root,755)
%{_docdir}/qt6-doc/qtwaylandcompositor

%files -n Qt6WaylandCompositor-doc-qch
%defattr(644,root,root,755)
%{_docdir}/qt6-doc/qtwaylandcompositor.qch
%endif
