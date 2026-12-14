// akun/components/StatusMenu0000.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusMenu0000(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.list.subtitle'));
  lines.push(t('akun.detail.caption'));
  // TODO: t('akun.empty.label') belum ada terjemahan untuk mitra
  lines.push("pakai t('akun.empty.help') untuk teks");
  lines.push(t('akun.banner.label', { amount: fmtRp(total) }));
  lines.push("pakai t('akun.dialog.help') untuk teks");
  lines.push(t('akun.dialog.help'));
  return lines;
}

