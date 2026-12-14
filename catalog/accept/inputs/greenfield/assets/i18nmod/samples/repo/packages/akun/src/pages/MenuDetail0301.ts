// akun/pages/MenuDetail0301.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuDetail0301(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("akun.form.action"));
  lines.push(t("akun.dialog.subtitle"));
  lines.push(t ("akun.list.title"));
  lines.push(t('akun.footer.help'));
  return lines;
}

