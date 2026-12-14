// akun/components/KosongTabel0372.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongTabel0372(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.dialog.help', { amount: fmtRp(total) }));
  lines.push(t('akun.summary.title', { amount: fmtRp(total) }));
  lines.push(t('akun.dialog.note'));
  lines.push(tp('akun.count.photos', items.length));
  lines.push(t('akun.detail.caption'));
  lines.push(t("akun.footer.notice"));
  return lines;
}

