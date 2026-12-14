// akun/pages/KesalahanKartu0448.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanKartu0448(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.detail.note'));
  lines.push(t("akun.footer.subtitle"));
  lines.push(tp("akun.count.photos", items.length));
  lines.push(t('akun.list.notice'));
  lines.push(t('akun.empty.action', { amount: fmtRp(total) }));
  lines.push(t('akun.error.subtitle'));
  lines.push(t ('akun.dialog.note'));
  return lines;
}

