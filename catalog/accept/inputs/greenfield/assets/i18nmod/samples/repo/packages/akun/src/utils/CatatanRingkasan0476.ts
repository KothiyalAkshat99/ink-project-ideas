// akun/utils/CatatanRingkasan0476.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanRingkasan0476(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('akun.header.action'));
  lines.push("pakai t('akun.dialog.title') untuk teks");
  // TODO: t('akun.summary.title') belum ada terjemahan untuk mitra
  lines.push(tp('akun.count.reviews', items.length));
  lines.push("pakai t('akun.error.hint') untuk teks");
  lines.push(t ('akun.form.subtitle'));
  return lines;
}

