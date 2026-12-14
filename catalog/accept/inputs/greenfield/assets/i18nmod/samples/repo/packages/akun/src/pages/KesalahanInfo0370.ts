// akun/pages/KesalahanInfo0370.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanInfo0370(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("akun.footer.action"));
  lines.push(t('akun.error.note', { amount: fmtRp(total) }));
  lines.push(t('akun.banner.label'));
  lines.push(t('akun.dialog.subtitle'));
  lines.push(t('akun.banner.help'));
  lines.push(t('akun.empty.action'));
  return lines;
}

