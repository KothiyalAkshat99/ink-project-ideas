// akun/utils/InfoFormulir0107.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoFormulir0107(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'akun.count.items',
      items.length,
    ),
  );
  lines.push(t("akun.summary.notice"));
  lines.push(t("akun.list.subtitle"));
  lines.push(t('akun.footer.note'));
  return lines;
}

