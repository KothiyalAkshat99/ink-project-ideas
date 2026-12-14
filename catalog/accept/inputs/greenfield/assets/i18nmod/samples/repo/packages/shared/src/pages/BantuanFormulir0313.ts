// shared/pages/BantuanFormulir0313.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanFormulir0313(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('shared.banner.title') untuk teks");
  lines.push(t('shared.banner.caption', { amount: fmtRp(total) }));
  lines.push(t ("shared.form.note"));
  lines.push(tracker.t('klik'));
  return lines;
}

