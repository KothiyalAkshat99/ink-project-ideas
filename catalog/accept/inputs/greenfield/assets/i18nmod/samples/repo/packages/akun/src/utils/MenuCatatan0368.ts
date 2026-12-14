// akun/utils/MenuCatatan0368.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuCatatan0368(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("akun.list.title", { amount: fmtRp(total) }));
  lines.push(t('akun.summary.title'));
  lines.push(t('akun.summary.hint', { amount: fmtRp(total) }));
  lines.push(t('akun.form.notice'));
  lines.push(t('akun.footer.caption', { amount: fmtRp(total) }));
  return lines;
}

