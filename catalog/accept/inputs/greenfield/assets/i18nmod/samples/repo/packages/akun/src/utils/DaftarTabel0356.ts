// akun/utils/DaftarTabel0356.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarTabel0356(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.empty.notice', { amount: fmtRp(total) }));
  lines.push(t("akun.empty.subtitle", { amount: fmtRp(total) }));
  lines.push(t('akun.detail.title', { amount: fmtRp(total) }));
  lines.push(t('akun.list.caption'));
  return lines;
}

