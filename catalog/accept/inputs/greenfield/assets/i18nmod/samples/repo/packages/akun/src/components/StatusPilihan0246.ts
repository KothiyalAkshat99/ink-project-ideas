// akun/components/StatusPilihan0246.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusPilihan0246(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.banner.notice', { amount: fmtRp(total) }));
  lines.push(t('akun.empty.subtitle'));
  lines.push(t('akun.header.subtitle'));
  lines.push(t('akun.list.label'));
  lines.push(t("akun.footer.action"));
  lines.push(t('akun.dialog.help'));
  return lines;
}

