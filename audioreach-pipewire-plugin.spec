%global debug_package %{nil}
%global vertag     v1.0.3
%global vertag_dir 1.0.3

Name:           audioreach-pipewire-plugin
Version:        1.0.3
Release:        2%{?dist}
Summary:        PipeWire plugin for AudioReach audio framework
License:        BSD-3-Clause
URL:            https://github.com/Audioreach/audioreach-pipewire-plugin
Source0:        %{url}/archive/refs/tags/%{vertag}.tar.gz#/%{name}-%{version}.tar.gz
Source1:        dmaheap.conf
Patch0:         0001-build-use-libdir-for-pipewire-module-path.patch
Patch1:         0002-pipewire-plugin-add-FNN-DOA-polling-via-PipeWire-met.patch

ExclusiveArch:  aarch64

BuildRequires:  autoconf
BuildRequires:  automake
BuildRequires:  libtool
BuildRequires:  make
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  pkgconfig
BuildRequires:  expat-devel
BuildRequires:  pkgconfig(agm)
BuildRequires:  pkgconfig(libpipewire-0.3)
BuildRequires:  pkgconfig(pal-headers)
BuildRequires:  pkgconfig(tinyalsa)
BuildRequires:  pkgconfig(spf)
BuildRequires:  pkgconfig(vui-intf-header)
BuildRequires:  systemd-rpm-macros

Requires:       pipewire
Requires:       wireplumber

%description
Provides a PipeWire module (libpipewire-module-pal) that integrates
AudioReach PAL devices with the PipeWire audio server, enabling audio
routing and processing through AudioReach DSP pipelines on Qualcomm
platforms.

%prep
%autosetup -n %{name}-%{vertag_dir} -p1

%build
autoreconf -fi
%configure
%make_build

%install
%make_install
install -D -m 0644 %{SOURCE1} %{buildroot}%{_unitdir}/pipewire.service.d/dmaheap.conf
# Remove .la file and unused pw-pal.pc (plugin only, no library consumers)
find %{buildroot} -name '*.la' -delete
find %{buildroot} -name 'pw-pal.pc' -delete
# libtool installs a copy to %%{_libdir}; only the pipewire-0.3/ copy is needed
rm -f %{buildroot}%{_libdir}/libpipewire-module-pal.so

%post
%systemd_post pipewire.service

%preun
%systemd_preun pipewire.service

%postun
%systemd_postun_with_restart pipewire.service

%files
%license LICENSE
%{_libdir}/pipewire-0.3/libpipewire-module-pal.so
%{_datadir}/pipewire/pipewire.conf.d/pw-pal-plugin.conf
%{_datadir}/pipewire/pipewire-pulse.conf.d/pal-compress-offload-sink.conf
%{_datadir}/wireplumber/wireplumber.conf.d/60-disable-alsa.conf
%{_datadir}/wireplumber/wireplumber.conf.d/90-device-detection.conf
%{_datadir}/wireplumber/scripts/90-device-detection.lua
%{_unitdir}/pipewire.service.d/dmaheap.conf

%changelog
* Fri Oct 30 2026 Karthik S <karthik.s@oss.qualcomm.com> - 1.0.3-2
- Adds a timer-driven poll (default 100ms, configurable via
  fnn.doa.interval_ms) of PAL_PARAM_ID_FNN_PLUS_DOA_ESTIMATE_MONITOR_WITH_TIMESTAMP
  for capture-only streams, publishing the result as properties on
  a new fnn-doa PipeWire metadata object.
- Add dmaheap.conf drop-in (SupplementaryGroups=dmaheap audio)
  so system-wide PipeWire can open /dev/dma_heap/system (0660).

* Tue Oct 27 2026 Febin Francis <ffrancis@qti.qualcomm.com> - 1.0.3-1
- Update to 1.0.3
- Add SVA voice-UI and MP3 compress offload support
- Fix capture silence and muted concurrent playback

* Fri Sep 25 2026 Chiluka Rohith <rchiluka@qti.qualcomm.com> - 1.0.0~AU84-2
- Replace the inline %%prep sed that rewrote the hardcoded /usr/lib
  pipewire module path with a proper patch (Patch0) so the fix is
  reviewable and can be submitted upstream
- The module install path now uses $(libdir), placing it in
  /usr/lib64/pipewire-0.3 on aarch64

* Wed Aug 19 2026 Qualcomm Linux <quic_linux@quicinc.com> - 1.0.0-1
- Initial RPM packaging of audioreach-pipewire-plugin version 1.0.0
