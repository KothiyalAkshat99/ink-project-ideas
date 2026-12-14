// akun/utils/DialogInfo0329.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogInfo0329(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('akun.count.items', items.length));
  lines.push(t('akun.banner.action', { amount: fmtRp(total) }));
  lines.push(t("akun.dialog.subtitle", { amount: fmtRp(total) }));
  lines.push(t("akun.summary.subtitle"));
  lines.push(t('akun.form.label'));
  // TODO: t('akun.list.note') belum ada terjemahan untuk mitra
  lines.push(tp("akun.count.stores", items.length));
  return lines;
}

