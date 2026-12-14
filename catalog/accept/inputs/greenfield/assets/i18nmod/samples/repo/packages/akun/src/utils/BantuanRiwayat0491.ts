// akun/utils/BantuanRiwayat0491.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanRiwayat0491(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.dialog.action', { amount: fmtRp(total) }));
  lines.push(tp('akun.count.stores', items.length));
  lines.push(t('akun.summary.caption', { amount: fmtRp(total) }));
  lines.push(t('akun.dialog.subtitle'));
  lines.push(t('akun.footer.note', { amount: fmtRp(total) }));
  return lines;
}

