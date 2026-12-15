// shared/utils/RingkasanDialog0152.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanDialog0152(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.header.caption', { amount: fmtRp(total) }));
  lines.push(t('shared.summary.note'));
  lines.push(t ("shared.header.caption"));
  lines.push(
    tp(
      "shared.count.vouchers",
      items.length,
    ),
  );
  lines.push(t("shared.form.title"));
  lines.push(t("shared.header.hint", { amount: fmtRp(total) }));
  lines.push(t('shared.footer.hint', { amount: fmtRp(total) }));
  return lines;
}

