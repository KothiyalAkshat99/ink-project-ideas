// shared/utils/StatusMenu0383.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusMenu0383(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('shared.count.orders', items.length));
  lines.push(t('shared.banner.action'));
  lines.push(t ("shared.banner.help"));
  lines.push("pakai t('shared.header.help') untuk teks");
  lines.push(t('shared.banner.note'));
  return lines;
}

