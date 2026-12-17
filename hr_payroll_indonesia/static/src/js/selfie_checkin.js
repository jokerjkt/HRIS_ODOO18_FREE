/** @odoo-module **/

import { registry } from "@web/core/registry";
import { Component, useState, useRef, onMounted, onWillUnmount } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";
import { rpc } from "@web/core/network/rpc";

class SelfieCheckIn extends Component {
    setup() {
        const nowInfo = this._formatClock(new Date());
        this.state = useState({
            mode: "idle", // idle, camera, capturing, sending, done
            action: "check_in",
            latitude: null,
            longitude: null,
            accuracy: null,
            gpsReady: false,
            gpsLoading: true,
            gpsError: null,
            photoData: null,
            result: null,
            errorMsg: null,
            facingMode: "user",
            clockTime: nowInfo.time,
            clockDate: nowInfo.date,
            statusLoading: true,
            employeeProfile: null,
            todayStatus: "none",
            nextAction: "check_in",
            checkInTime: null,
            checkOutTime: null,
            zoneName: null,
            insideFence: false,
            zonesCount: 0,
        });

        this.videoRef = useRef("video");
        this.canvasRef = useRef("canvas");
        this.stream = null;
        this.clockTimer = null;
        this.notification = useService("notification");

        onMounted(() => {
            this.clockTimer = setInterval(() => {
                const info = this._formatClock(new Date());
                this.state.clockTime = info.time;
                this.state.clockDate = info.date;
            }, 1000);
            this._loadStatus();
            this._startGPS();
        });

        onWillUnmount(() => {
            this._stopCamera();
            if (this.clockTimer) {
                clearInterval(this.clockTimer);
                this.clockTimer = null;
            }
        });
    }

    _formatClock(d) {
        const time = d.toLocaleTimeString("id-ID", {
            hour: "2-digit",
            minute: "2-digit",
            second: "2-digit",
            hour12: false,
        });
        const date = d.toLocaleDateString("id-ID", {
            weekday: "long",
            day: "numeric",
            month: "long",
            year: "numeric",
        });
        return { time, date };
    }

    get employeeInitials() {
        const name = this.state.employeeProfile?.name || "HR";
        return name
            .split(/\s+/)
            .filter(Boolean)
            .slice(0, 2)
            .map((p) => p[0].toUpperCase())
            .join("");
    }

    get primaryActionLabel() {
        return this.state.nextAction === "check_out"
            ? "Mulai Selfie Check-Out"
            : "Mulai Selfie Check-In";
    }

    // ── Status & Geofence ────────────────────────────────────────────────

    async _loadStatus(withCoords = false) {
        this.state.statusLoading = true;
        try {
            const payload = {};
            if (withCoords && this.state.latitude !== null && this.state.longitude !== null) {
                payload.latitude = this.state.latitude;
                payload.longitude = this.state.longitude;
            }
            const res = await rpc("/hr_payroll_indonesia/selfie_checkin_status", payload);
            if (res && res.linked) {
                this.state.employeeProfile = res.employee;
                this.state.todayStatus = res.today_status;
                this.state.nextAction = res.next_action || "check_in";
                this.state.action = this.state.nextAction;
                this.state.checkInTime = res.check_in_time;
                this.state.checkOutTime = res.check_out_time;
                this.state.zoneName = res.zone_name;
                this.state.insideFence = Boolean(res.inside_fence);
                this.state.zonesCount = res.zones_count || 0;
            } else if (res) {
                this.state.zonesCount = res.zones_count || 0;
            }
        } catch (_err) {
            // Keep UI usable even if status probe fails transiently
        } finally {
            this.state.statusLoading = false;
        }
    }

    // ── GPS ──────────────────────────────────────────────────────────────

    _startGPS() {
        if (!navigator.geolocation) {
            this.state.gpsLoading = false;
            this.state.gpsReady = false;
            this.state.gpsError = "GPS tidak tersedia di browser ini.";
            return;
        }

        this.state.gpsLoading = true;
        navigator.geolocation.getCurrentPosition(
            (pos) => {
                this.state.latitude = pos.coords.latitude;
                this.state.longitude = pos.coords.longitude;
                this.state.accuracy = pos.coords.accuracy;
                this.state.gpsReady = true;
                this.state.gpsLoading = false;
                this.state.gpsError = null;
                this._loadStatus(true);
            },
            (err) => {
                this.state.gpsLoading = false;
                this.state.gpsReady = false;
                this.state.gpsError = `Lokasi GPS belum aktif: ${err.message}`;
            },
            {
                enableHighAccuracy: true,
                timeout: 15000,
                maximumAge: 30000,
            }
        );
    }

    onRetryGPS() {
        this.state.gpsError = null;
        this._startGPS();
    }

    // ── Camera ───────────────────────────────────────────────────────────

    async _startCamera() {
        try {
            this.state.mode = "camera";
            this.stream = await navigator.mediaDevices.getUserMedia({
                video: {
                    facingMode: this.state.facingMode,
                    width: { ideal: 640 },
                    height: { ideal: 480 },
                },
                audio: false,
            });

            if (this.videoRef.el) {
                this.videoRef.el.srcObject = this.stream;
                await this.videoRef.el.play();
            }
        } catch (err) {
            this.state.mode = "idle";
            this.state.errorMsg = `Kamera error: ${err.message}`;
            this.notification.add(this.state.errorMsg, { type: "danger" });
        }
    }

    _stopCamera() {
        if (this.stream) {
            this.stream.getTracks().forEach((track) => track.stop());
            this.stream = null;
        }
    }

    _capturePhoto() {
        const video = this.videoRef.el;
        const canvas = this.canvasRef.el;
        if (!video || !canvas) return null;

        canvas.width = video.videoWidth || 640;
        canvas.height = video.videoHeight || 480;

        const ctx = canvas.getContext("2d");
        ctx.save();
        if (this.state.facingMode === "user") {
            ctx.translate(canvas.width, 0);
            ctx.scale(-1, 1);
        }
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
        ctx.restore();

        // Add NusaHR timestamp + GPS watermark
        ctx.fillStyle = "rgba(15, 23, 42, 0.78)";
        ctx.fillRect(0, canvas.height - 44, canvas.width, 44);
        ctx.fillStyle = "#ffffff";
        ctx.font = "600 13px monospace";
        const now = new Date().toLocaleString("id-ID");
        const zoneTag = this.state.zoneName ? ` | ${this.state.zoneName}` : "";
        ctx.fillText(
            `NusaHR • ${now} | ${this.state.latitude?.toFixed(5)}, ${this.state.longitude?.toFixed(5)}${zoneTag}`,
            12,
            canvas.height - 17
        );

        return canvas.toDataURL("image/jpeg", 0.85);
    }

    // ── Actions ──────────────────────────────────────────────────────────

    async onStartCamera() {
        this.state.errorMsg = null;
        this.state.photoData = null;
        this.state.result = null;
        await this._startCamera();
    }

    async onSwitchCamera() {
        this.state.facingMode =
            this.state.facingMode === "user" ? "environment" : "user";
        this._stopCamera();
        await this._startCamera();
    }

    onCapture() {
        const photo = this._capturePhoto();
        if (photo) {
            this.state.photoData = photo;
            this._stopCamera();
            this.state.mode = "capturing";
        }
    }

    async onRetake() {
        this.state.photoData = null;
        this.state.mode = "camera";
        await this._startCamera();
    }

    async onSubmit() {
        if (!this.state.gpsReady) {
            this.state.errorMsg = "GPS belum siap. Aktifkan izin lokasi dan coba muat ulang GPS.";
            return;
        }

        this.state.mode = "sending";
        this.state.errorMsg = null;

        try {
            const deviceInfo = navigator.userAgent;
            let photoB64 = "";
            if (this.state.photoData) {
                photoB64 = this.state.photoData.split(",")[1] || "";
            }

            const result = await rpc("/hr_payroll_indonesia/selfie_checkin", {
                latitude: this.state.latitude,
                longitude: this.state.longitude,
                accuracy: this.state.accuracy,
                photo: photoB64,
                device_type: "mobile",
                device_info: deviceInfo,
            });

            if (result.success) {
                this.state.result = result;
                this.state.mode = "done";
                this.state.action =
                    result.action === "check_out" ? "check_out" : "check_in";
                await this._loadStatus(true);

                this.notification.add(
                    `Absensi berhasil: ${result.action === "check_out" ? "Check Out" : "Check In"} — ${result.employee}`,
                    { type: "success" }
                );
            } else {
                this.state.errorMsg = result.error || "Gagal mengirim absensi";
                this.state.mode = "idle";
                this.notification.add(this.state.errorMsg, { type: "danger" });
            }
        } catch (err) {
            this.state.errorMsg = `Error: ${err.message || err}`;
            this.state.mode = "idle";
            this.notification.add(this.state.errorMsg, { type: "danger" });
        }
    }

    onReset() {
        this._stopCamera();
        this.state.mode = "idle";
        this.state.photoData = null;
        this.state.result = null;
        this.state.errorMsg = null;
        this._loadStatus(this.state.gpsReady);
        this._startGPS();
    }
}

SelfieCheckIn.template = "hr_payroll_indonesia.SelfieCheckIn";

registry.category("actions").add("hr_payroll_indonesia.selfie_checkin", SelfieCheckIn);
