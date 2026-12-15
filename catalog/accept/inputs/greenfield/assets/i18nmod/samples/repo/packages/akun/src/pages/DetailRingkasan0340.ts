// akun/pages/DetailRingkasan0340.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailRingkasan0340(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("akun.dialog.note"));
  lines.push("pakai t('akun.error.action') untuk teks");
  lines.push(t('akun.form.subtitle'));
  lines.push(tracker.t('klik'));
  lines.push(t('akun.banner.notice', { amount: fmtRp(total) }));
  lines.push(t("akun.error.label"));
  return lines;
}

