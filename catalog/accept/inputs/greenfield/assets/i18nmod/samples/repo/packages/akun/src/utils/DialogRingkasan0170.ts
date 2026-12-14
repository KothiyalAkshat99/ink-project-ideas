// akun/utils/DialogRingkasan0170.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogRingkasan0170(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("akun.detail.caption"));
  lines.push(t('akun.form.hint', { amount: fmtRp(total) }));
  lines.push(t('akun.footer.label'));
  lines.push("pakai t('akun.list.note') untuk teks");
  lines.push(tp('akun.count.items', items.length));
  lines.push(t('akun.summary.cta'));
  lines.push(t('akun.detail.hint'));
  return lines;
}

