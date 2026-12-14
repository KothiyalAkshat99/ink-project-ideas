// pencarian/utils/CatatanKartu0224.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanKartu0224(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.header.hint', { amount: fmtRp(total) }));
  lines.push(
    tp(
      "pencarian.count.orders",
      items.length,
    ),
  );
  lines.push(t('pencarian.header.title'));
  lines.push("pakai t('pencarian.summary.help') untuk teks");
  lines.push("pakai t('pencarian.footer.cta') untuk teks");
  lines.push(t('pencarian.empty.caption'));
  lines.push(t("pencarian.error.action"));
  return lines;
}

