// akun/components/MenuPilihan0336.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuPilihan0336(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('akun.dialog.title') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(t('akun.form.note', { amount: fmtRp(total) }));
  lines.push("pakai t('akun.banner.subtitle') untuk teks");
  return lines;
}

