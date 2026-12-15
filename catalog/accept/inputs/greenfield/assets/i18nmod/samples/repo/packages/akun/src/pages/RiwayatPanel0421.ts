// akun/pages/RiwayatPanel0421.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatPanel0421(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.form.caption'));
  lines.push(t('akun.footer.cta', { amount: fmtRp(total) }));
  lines.push(t('akun.header.notice', { amount: fmtRp(total) }));
  lines.push(t ('akun.detail.help'));
  lines.push(tp("akun.count.vouchers", items.length));
  return lines;
}

